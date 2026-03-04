"""
Quick test script to verify the system works
Run: python test_system.py
"""
import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(__file__))

from utils.logger import get_logger

logger = get_logger("test_system")


def test_imports():
    """Test that all modules can be imported"""
    logger.info("Testing imports...")
    try:
        from config.settings import INITIAL_PORTFOLIO_VALUE
        from data.database import get_db
        from models.user import User
        from models.market import Market
        from models.trade import Trade
        from api.polymarket_api import get_api
        from analysis.user_analytics import UserAnalytics
        from analysis.strategy_analyzer import StrategyAnalyzer
        from trading.portfolio_manager import PortfolioManager
        from trading.risk_manager import RiskManager
        from trading.signal_generator import SignalGenerator
        from trading.executor import TradeExecutor
        from backtest.backtester import Backtester
        logger.info("✓ All imports successful")
        return True
    except Exception as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_database():
    """Test database initialization"""
    logger.info("\nTesting database...")
    try:
        from data.database import get_db
        db = get_db()
        logger.info("✓ Database initialized")
        return True
    except Exception as e:
        logger.error(f"✗ Database test failed: {e}")
        return False


def test_api():
    """Test API and data generation"""
    logger.info("\nTesting API...")
    try:
        from api.polymarket_api import get_api
        api = get_api()
        logger.info(f"✓ API initialized")
        logger.info(f"  - Users: {len(api.users)}")
        logger.info(f"  - Markets: {len(api.markets)}")
        logger.info(f"  - Trades: {len(api.trades)}")
        return True
    except Exception as e:
        logger.error(f"✗ API test failed: {e}")
        return False


def test_user_analytics():
    """Test user analytics"""
    logger.info("\nTesting user analytics...")
    try:
        from api.polymarket_api import get_api
        from analysis.user_analytics import UserAnalytics
        
        api = get_api()
        analytics = UserAnalytics(api)
        
        top_users = analytics.find_top_users(limit=5)
        logger.info(f"✓ User analytics working")
        logger.info(f"  - Found {len(top_users)} top users")
        if top_users:
            logger.info(f"  - Top user: {top_users[0]['user_name']} ({top_users[0]['win_rate']:.2%})")
        return True
    except Exception as e:
        logger.error(f"✗ User analytics test failed: {e}")
        return False


def test_portfolio():
    """Test portfolio management"""
    logger.info("\nTesting portfolio management...")
    try:
        from trading.portfolio_manager import PortfolioManager
        
        portfolio = PortfolioManager(initial_capital=100000)
        portfolio.open_position("test_market", "yes", 100, 0.50)
        
        logger.info(f"✓ Portfolio management working")
        logger.info(f"  - Initial: ${portfolio.initial_capital:,.2f}")
        logger.info(f"  - Positions: {len(portfolio.get_all_positions())}")
        logger.info(f"  - Cash: ${portfolio.get_cash():,.2f}")
        return True
    except Exception as e:
        logger.error(f"✗ Portfolio test failed: {e}")
        return False


def test_signals():
    """Test signal generation"""
    logger.info("\nTesting signal generation...")
    try:
        from api.polymarket_api import get_api
        from trading.signal_generator import SignalGenerator
        
        api = get_api()
        signal_gen = SignalGenerator(api)
        signals = signal_gen.generate_all_signals()
        
        logger.info(f"✓ Signal generation working")
        logger.info(f"  - Generated {len(signals)} signals")
        return True
    except Exception as e:
        logger.error(f"✗ Signal generation test failed: {e}")
        return False


def test_backtest():
    """Test backtester"""
    logger.info("\nTesting backtester...")
    try:
        from api.polymarket_api import get_api
        from backtest.backtester import Backtester
        
        api = get_api()
        backtester = Backtester(api)
        results = backtester.run_copy_trading_backtest(top_users_limit=5)
        
        logger.info(f"✓ Backtester working")
        logger.info(f"  - Final capital: ${results['final_capital']:,.2f}")
        logger.info(f"  - Return: {results['total_return_percent']:.2f}%")
        logger.info(f"  - Trades: {results['trades_executed']}")
        logger.info(f"  - Win rate: {results['win_rate']:.2%}")
        return True
    except Exception as e:
        logger.error(f"✗ Backtester test failed: {e}")
        return False


def test_config_manager():
    """Test config manager update/reload"""
    logger.info("\nTesting config manager...")
    try:
        from config.config_manager import ConfigManager
        # read current value, change and revert
        current = ConfigManager.get_all().get('TOP_USERS_COUNT')
        ConfigManager.update({'TOP_USERS_COUNT': 123})
        ConfigManager.reload()
        updated = ConfigManager.get_all().get('TOP_USERS_COUNT')
        logger.info(f"✓ ConfigManager updated value to {updated}")
        # revert
        ConfigManager.update({'TOP_USERS_COUNT': current})
        ConfigManager.reload()
        return updated == 123
    except Exception as e:
        logger.error(f"✗ ConfigManager test failed: {e}")
        return False


def test_web_import():
    """Verify web UI modules import and scheduler start"""
    logger.info("\nTesting web UI import and scheduler...")
    try:
        from web import app as webapp
        # create app instance and start scheduler briefly
        webapp.start_scheduler()
        # scheduler thread should be alive
        alive = webapp._scheduler_thread is not None and webapp._scheduler_thread.is_alive()
        logger.info(f"✓ Scheduler thread alive: {alive}")
        # stop for cleanup
        webapp.stop_scheduler()
        return alive
    except Exception as e:
        logger.error(f"✗ Web UI import test failed: {e}")
        return False


def test_web_routes():
    """Use Flask test client to hit a few endpoints"""
    logger.info("\nTesting web UI routes...")
    try:
        from web.app import app as webapp
        client = webapp.test_client()
        res = client.get("/")
        assert res.status_code == 200
        res = client.get("/status")
        assert res.status_code == 200
        res = client.get("/run")
        assert res.status_code in (302,200)
        res = client.get("/scheduler/stop")
        assert res.status_code in (302,200)
        res = client.get("/scheduler/start")
        assert res.status_code in (302,200)
        logger.info("✓ Web routes responded OK")
        return True
    except Exception as e:
        logger.error(f"✗ Web routes test failed: {e}")
        return False


def main():
    """Run all tests"""
    logger.info("=" * 70)
    logger.info("POLYMARKET TRADING SYSTEM - TEST SUITE")
    logger.info("=" * 70)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("API", test_api),
        ("User Analytics", test_user_analytics),
        ("Portfolio Management", test_portfolio),
        ("Signal Generation", test_signals),
        ("Backtester", test_backtest),
        ("Config Manager", test_config_manager),
        ("Web UI import", test_web_import),
        ("Web routes", test_web_routes),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            logger.error(f"Unexpected error in {name}: {e}")
            results[name] = False
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("TEST SUMMARY")
    logger.info("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, passed_test in results.items():
        status = "✓ PASS" if passed_test else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info("=" * 70)
    logger.info(f"Results: {passed}/{total} tests passed")
    logger.info("=" * 70)
    
    if passed == total:
        logger.info("\n✓ All systems operational!")
        return 0
    else:
        logger.error(f"\n✗ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
