"""
Flask web UI for Polymarket trading system
"""
import sys, os
# ensure project root is on path when running as script
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, render_template, request, redirect, url_for, flash
import threading
import time

from config.config_manager import ConfigManager
from main import PolymarketTradingSystem
from utils.logger import get_logger

logger = get_logger(__name__)

# explicitly set template folder to ensure Flask finds templates
import os
template_dir = os.path.join(os.path.dirname(__file__), 'templates')
static_dir = os.path.join(os.path.dirname(__file__), 'static')

# Debug info
print(f"[Flask] Template folder: {template_dir}")
print(f"[Flask] Static folder: {static_dir}")
print(f"[Flask] Templates exist: {os.path.exists(template_dir)}")
if os.path.exists(template_dir):
    print(f"[Flask] Files in templates: {os.listdir(template_dir)}")

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = "change-this-secret"  # for flash messages

# shared system instance
system = PolymarketTradingSystem()

# background scheduler state
_scheduler_thread = None
_stop_scheduler = False
_last_run_time = None  # timestamp of the last scheduler invocation


def scheduler_loop(interval_seconds: int = None):
    """Run periodic analysis/trade every interval"""
    global _stop_scheduler, _last_run_time
    # determine interval from settings if not provided
    from config import settings
    if interval_seconds is None:
        interval_seconds = getattr(settings, "SCHEDULER_INTERVAL_SECONDS", 1800)
    while not _stop_scheduler:
        try:
            logger.info("[scheduler] performing periodic signal check")
            _last_run_time = time.strftime("%Y-%m-%d %H:%M:%S")
            signals = system.generate_and_display_signals()
            if signals:
                system.execute_trading_strategy(signals)
        except Exception as e:
            logger.error(f"[scheduler] error: {e}")
        time.sleep(interval_seconds)


def start_scheduler():
    global _scheduler_thread, _stop_scheduler
    if _scheduler_thread is None or not _scheduler_thread.is_alive():
        _stop_scheduler = False
        _scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
        _scheduler_thread.start()
        logger.info("Scheduler started")


def stop_scheduler():
    global _stop_scheduler
    _stop_scheduler = True
    logger.info("Scheduler stopped")

@app.route("/run")
def run_now():
    """Trigger a single signal check immediately"""
    try:
        signals = system.generate_and_display_signals()
        if signals:
            system.execute_trading_strategy(signals)
        flash("Manual run completed")
    except Exception as e:
        flash(f"Error during manual run: {e}")
    return redirect(url_for("dashboard"))

@app.route("/scheduler/<action>")
def scheduler_control(action):
    """Start or stop the background scheduler"""
    if action == "start":
        start_scheduler()
        flash("Scheduler started")
    elif action == "stop":
        stop_scheduler()
        flash("Scheduler stopped")
    return redirect(url_for("dashboard"))


@app.route("/")
def dashboard():
    """Show portfolio summary and recent trades"""
    portfolio = system.portfolio.get_portfolio_summary()
    # for simplicity, show last 5 trades from history
    recent_trades = system.portfolio.trade_history[-5:]
    settings = ConfigManager.get_all()
    
    # Debug: log template info
    logger.info(f"[dashboard] rendering dashboard.html from {app.template_folder}")
    logger.info(f"[dashboard] portfolio: {portfolio}")
    
    rendered = render_template(
        "dashboard.html",
        portfolio=portfolio,
        trades=recent_trades,
        settings=settings,
        _scheduler_running=_scheduler_thread is not None and _scheduler_thread.is_alive(),
        last_run=_last_run_time,
    )
    
    # Log first 200 chars of rendered output to verify it has the right content
    logger.info(f"[dashboard] rendered HTML preview: {rendered[:200]}")
    
    return rendered

@app.route("/refresh")
def refresh_dashboard():
    """Refresh dashboard without taking any action"""
    flash("Dashboard refreshed", "message")
    return redirect(url_for("dashboard"))


@app.route("/settings", methods=["GET", "POST"])
def settings_page():
    if request.method == "POST":
        updates = {}
        for key, val in request.form.items():
            if not key.isupper():
                continue
            # try convert to number
            if val.isdigit():
                updates[key] = int(val)
            else:
                try:
                    updates[key] = float(val)
                except ValueError:
                    updates[key] = val
        ConfigManager.update(updates)
        ConfigManager.reload()
        flash("Settings updated, restart web server to apply some changes.")
        return redirect(url_for("settings_page"))

    settings = ConfigManager.get_all()
    return render_template("settings.html", settings=settings)


@app.route("/status")
def status():
    """Return JSON status (for AJAX polling) and optionally redirect to dashboard"""
    from flask import jsonify
    portfolio = system.portfolio.get_portfolio_summary()
    # Heuristic: return JSON when client prefers JSON (API / AJAX calls)
    # Check if Accept header explicitly requests JSON
    accept_header = request.headers.get('Accept', '')
    if 'application/json' in accept_header or request.args.get('format') == 'json':
        return jsonify({
            "portfolio": portfolio,
            "scheduler_running": _scheduler_thread is not None and _scheduler_thread.is_alive(),
            "last_run": _last_run_time,
        })
    # If accessed from a browser that prefers HTML, redirect to dashboard
    return redirect(url_for("dashboard"))


@app.route("/test/force_trade")
def force_trade():
    """TEST ONLY: Force a trade execution for testing purposes"""
    from flask import jsonify
    from trading.signal_generator import TradingSignal, SignalStrength
    from datetime import datetime
    
    try:
        # Get any open market
        markets = system.api.get_markets(status='open')
        if not markets:
            return jsonify({"error": "No open markets available"}), 400
        
        market = markets[0]
        
        # Create a forced test signal
        test_signal = TradingSignal(
            market_id=market.id,
            market_title=market.title,
            predicted_outcome='yes',
            confidence=0.85,
            signal_strength=SignalStrength.VERY_STRONG,
            source='test_forced',
            generated_at=datetime.now(),
            execution_price=market.yes_probability
        )
        
        logger.info(f"[TEST] Forcing trade execution: {test_signal}")
        
        # Execute the signal directly
        executed = system.executor.execute_multiple_signals([test_signal], max_positions=1)
        
        portfolio = system.portfolio.get_portfolio_summary()
        
        return jsonify({
            "success": True,
            "executed": executed,
            "signal": {
                "market": market.title,
                "outcome": test_signal.predicted_outcome,
                "confidence": test_signal.confidence
            },
            "portfolio": portfolio
        })
    except Exception as e:
        logger.error(f"[TEST] Force trade error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    start_scheduler()
    app.run(host="0.0.0.0", port=5000)
