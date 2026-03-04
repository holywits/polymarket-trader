"""
Example usage and testing scripts
"""
import sys
from datetime import datetime

from api.polymarket_api import get_api
from analysis.user_analytics import UserAnalytics
from analysis.strategy_analyzer import StrategyAnalyzer
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager
from trading.signal_generator import SignalGenerator, SignalStrength
from trading.executor import TradeExecutor
from backtest.backtester import Backtester
from utils.logger import get_logger

logger = get_logger(__name__)


def example_1_find_top_users():
    """Example 1: Find top performing traders by category"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 1: Find Top Users by Category")
    logger.info("="*80)

    api = get_api()
    analytics = UserAnalytics(api)

    # Find top users overall
    top_users = analytics.find_top_users(limit=10, min_win_rate=0.55)
    logger.info(f"\nTop 10 Users (Overall):")
    for user in top_users[:5]:
        logger.info(f"  • {user['user_name']}: {user['win_rate']:.2%} win rate, ${user['total_profit_loss']:,.0f} P&L")

    # Find top users in specific category
    top_crypto = analytics.get_category_leaders("crypto", limit=5)
    logger.info(f"\nTop Crypto Traders:")
    for user in top_crypto:
        logger.info(f"  • {user['user_name']}: {user['win_rate']:.2%} win rate")


def example_2_copy_trading():
    """Example 2: Analyze copy trading opportunity"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 2: Copy Trading Analysis")
    logger.info("="*80)

    api = get_api()
    analytics = UserAnalytics(api)
    signal_gen = SignalGenerator(api)

    # Get top users
    top_users = signal_gen.user_analytics.find_top_users(limit=5)

    logger.info(f"\nTop 5 users to copy:")
    for i, user in enumerate(top_users, 1):
        logger.info(f"{i}. {user['user_name']} ({user['category']})")
        logger.info(f"   Win Rate: {user['win_rate']:.2%}")
        logger.info(f"   Expectancy: ${user.get('expectancy', 0):.2f} per trade")

        # Show recent trades trend
        trend = analytics.get_user_trend(user['user_id'], days=30)
        logger.info(f"   Recent (30d): {trend['recent_win_rate']:.2%} win rate, ${trend['recent_profit_loss']:,.0f} P&L")


def example_3_portfolio_management():
    """Example 3: Portfolio and position management"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 3: Portfolio Management")
    logger.info("="*80)

    # Create portfolio
    portfolio = PortfolioManager(initial_capital=100000)
    logger.info(f"\nInitial Portfolio: ${portfolio.initial_capital:,.2f}")

    # Open positions
    portfolio.open_position("market_1", "yes", quantity=100, entry_price=0.45)
    portfolio.open_position("market_2", "no", quantity=150, entry_price=0.35)

    logger.info(f"\nOpened 2 positions")
    logger.info(f"Available Cash: ${portfolio.cash:,.2f}")
    logger.info(f"Positions Value: ${portfolio.positions_value:,.2f}")

    # Update prices
    portfolio.update_position_price("market_1", "yes", 0.52)
    portfolio.update_position_price("market_2", "no", 0.38)

    logger.info(f"\nAfter price update:")
    logger.info(f"Unrealized P&L: ${portfolio.total_unrealized_pnl:,.2f}")
    logger.info(f"Total Value: ${portfolio.total_portfolio_value:,.2f}")

    portfolio.print_summary()


def example_4_risk_management():
    """Example 4: Risk management"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 4: Risk Management")
    logger.info("="*80)

    portfolio = PortfolioManager(initial_capital=100000)
    risk_manager = RiskManager(portfolio)

    # Simulate losses
    portfolio.cash -= 5000  # 5% loss
    risk_manager.update_max_values()

    logger.info(f"\nPortfolio after 5% loss:")
    logger.info(f"Value: ${portfolio.total_portfolio_value:,.2f}")
    logger.info(f"Daily Loss %: {(portfolio.initial_capital - portfolio.total_portfolio_value) / portfolio.initial_capital * 100:.2f}%")

    # Check limits
    logger.info(f"\nRisk Check:")
    logger.info(f"Daily Loss Limit: {5}% (triggered: {risk_manager.check_daily_loss_limit()})")
    logger.info(f"Drawdown Limit: {10}% (triggered: {risk_manager.check_drawdown_limit()})")
    logger.info(f"Stop Loss: {2}% (triggered: {risk_manager.check_stop_loss()})")

    risk_manager.print_risk_summary()


def example_5_trading_signals():
    """Example 5: Generate and rank trading signals"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 5: Trading Signals")
    logger.info("="*80)

    api = get_api()
    signal_gen = SignalGenerator(api)

    # Generate all signals
    all_signals = signal_gen.generate_all_signals()
    logger.info(f"\nTotal signals generated: {len(all_signals)}")

    # Filter by strength
    strong_signals = signal_gen.filter_signals_by_strength(all_signals, SignalStrength.STRONG)
    logger.info(f"Strong signals: {len(strong_signals)}")

    # Rank by confidence
    ranked = signal_gen.rank_signals(strong_signals)

    logger.info(f"\nTop 5 signals:")
    for i, signal in enumerate(ranked[:5], 1):
        logger.info(f"{i}. {signal.market_title}")
        logger.info(f"   Outcome: {signal.predicted_outcome}")
        logger.info(f"   Confidence: {signal.confidence:.2%}")
        logger.info(f"   Source: {signal.source}")


def example_6_backtesting():
    """Example 6: Backtest trading strategies"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 6: Backtesting")
    logger.info("="*80)

    api = get_api()
    backtester = Backtester(api)

    logger.info("\nBacktest 1: Copy Trading Strategy")
    results1 = backtester.run_copy_trading_backtest(top_users_limit=10)
    backtester.print_backtest_summary()

    logger.info("\nBacktest 2: Market Momentum Strategy")
    results2 = backtester.run_market_momentum_backtest()
    backtester.print_backtest_summary()

    # Compare results
    logger.info(f"\n{'='*80}")
    logger.info("STRATEGY COMPARISON")
    logger.info(f"{'='*80}")
    logger.info(f"Copy Trading Return: {results1['total_return_percent']:.2f}%")
    logger.info(f"Momentum Return: {results2['total_return_percent']:.2f}%")


def example_7_trade_execution():
    """Example 7: Execute trades based on signals"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 7: Trade Execution")
    logger.info("="*80)

    api = get_api()
    portfolio = PortfolioManager(initial_capital=50000)
    risk_manager = RiskManager(portfolio)
    signal_gen = SignalGenerator(api)
    executor = TradeExecutor(portfolio, risk_manager, api)

    # Generate signals
    signals = signal_gen.generate_all_signals()
    strong_signals = signal_gen.filter_signals_by_strength(signals, SignalStrength.STRONG)
    ranked_signals = signal_gen.rank_signals(strong_signals)

    logger.info(f"\nAvailable signals: {len(ranked_signals)}")
    logger.info(f"Initial capital: ${portfolio.initial_capital:,.2f}\n")

    # Execute signals
    executed = executor.execute_multiple_signals(ranked_signals, max_positions=3)
    logger.info(f"Executed {executed} signals")

    # Show results
    portfolio.print_summary()
    risk_manager.print_risk_summary()


def example_8_strategy_optimization():
    """Example 8: Optimize strategy parameters"""
    logger.info("\n" + "="*80)
    logger.info("EXAMPLE 8: Strategy Parameter Optimization")
    logger.info("="*80)

    api = get_api()
    backtester = Backtester(api)

    # Simple strategy function
    def momentum_strategy(trade, api, threshold=0.5):
        """Simple momentum strategy"""
        return True if random.random() > threshold else False

    # Parameter grid
    param_grid = {
        'threshold': [0.3, 0.5, 0.7]
    }

    # This would run multiple backtests, but we'll skip for now
    logger.info("Parameter optimization would test different parameters...")
    logger.info("Parameters to test: threshold = [0.3, 0.5, 0.7]")


def run_all_examples():
    """Run all examples"""
    examples = [
        ("1", "Find Top Users", example_1_find_top_users),
        ("2", "Copy Trading", example_2_copy_trading),
        ("3", "Portfolio Management", example_3_portfolio_management),
        ("4", "Risk Management", example_4_risk_management),
        ("5", "Trading Signals", example_5_trading_signals),
        ("6", "Backtesting", example_6_backtesting),
        ("7", "Trade Execution", example_7_trade_execution),
    ]

    logger.info("\n" + "="*80)
    logger.info("POLYMARKET TRADING SYSTEM - EXAMPLES")
    logger.info("="*80)

    for num, name, func in examples:
        try:
            func()
        except Exception as e:
            logger.error(f"Error in Example {num}: {e}", exc_info=True)
        logger.info("")


if __name__ == "__main__":
    # Run single example or all
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        examples_map = {
            "1": example_1_find_top_users,
            "2": example_2_copy_trading,
            "3": example_3_portfolio_management,
            "4": example_4_risk_management,
            "5": example_5_trading_signals,
            "6": example_6_backtesting,
            "7": example_7_trade_execution,
        }
        if example_num in examples_map:
            examples_map[example_num]()
        else:
            logger.error(f"Unknown example: {example_num}")
    else:
        # Run all examples
        run_all_examples()
