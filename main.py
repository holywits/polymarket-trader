"""
Main application for Polymarket trading system
"""
from typing import Optional
from datetime import datetime
import argparse
import sys

from api.polymarket_api import get_api
from analysis.user_analytics import UserAnalytics
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager
from trading.signal_generator import SignalGenerator, SignalStrength
from trading.executor import TradeExecutor
from backtest.backtester import Backtester
from utils.logger import get_logger
from config.settings import (
    INITIAL_PORTFOLIO_VALUE, MIN_WINNING_RATE,
    TOP_USERS_COUNT, CATEGORIES
)

logger = get_logger(__name__)


class PolymarketTradingSystem:
    """Main trading system"""

    def __init__(self, initial_capital: float = INITIAL_PORTFOLIO_VALUE):
        self.api = get_api()
        self.portfolio = PortfolioManager(initial_capital)
        self.risk_manager = RiskManager(self.portfolio)
        self.signal_generator = SignalGenerator(self.api)
        self.executor = TradeExecutor(self.portfolio, self.risk_manager, self.api)
        self.user_analytics = UserAnalytics(self.api)
        logger.info(f"Polymarket Trading System initialized with ${initial_capital:,.2f}")

    def find_top_traders(self, limit: int = TOP_USERS_COUNT, category: Optional[str] = None) -> None:
        """Find and display top traders"""
        logger.info(f"\n{'='*80}")
        logger.info(f"TOP TRADERS ANALYSIS")
        logger.info(f"{'='*80}")

        top_users = self.user_analytics.find_top_users(
            limit=limit,
            min_win_rate=MIN_WINNING_RATE,
            category=category
        )

        if not top_users:
            logger.info("No top traders found")
            return

        logger.info(f"\nFound {len(top_users)} top traders (min_win_rate={MIN_WINNING_RATE:.0%})\n")

        for i, user in enumerate(top_users[:10], 1):
            logger.info(f"{i}. {user['user_name']} ({user['category']})")
            logger.info(f"   Win Rate: {user['win_rate']:.2%}")
            logger.info(f"   Trades: {user['total_trades']}")
            logger.info(f"   Profit/Loss: ${user['total_profit_loss']:,.2f}")
            logger.info(f"   Expectancy: ${user.get('expectancy', 0):.2f}")
            logger.info("")

    def analyze_market_opportunities(self) -> None:
        """Analyze market opportunities"""
        logger.info(f"\n{'='*80}")
        logger.info(f"MARKET OPPORTUNITY ANALYSIS")
        logger.info(f"{'='*80}\n")

        # Get active markets
        markets = self.api.get_markets(status='open')
        logger.info(f"Total active markets: {len(markets)}\n")

        # Group by category
        markets_by_category = {}
        for market in markets:
            category = market.category or "other"
            if category not in markets_by_category:
                markets_by_category[category] = []
            markets_by_category[category].append(market)

        for category in CATEGORIES:
            if category not in markets_by_category:
                continue

            category_markets = markets_by_category[category]
            logger.info(f"{category.upper()} - {len(category_markets)} markets")

            for market in category_markets[:3]:
                logger.info(f"  • {market.title}")
                logger.info(f"    Volume: ${market.volume:,.2f}")
                logger.info(f"    Probability YES: {market.yes_probability:.1%}")
                logger.info("")

    def generate_and_display_signals(self, min_strength: SignalStrength = SignalStrength.STRONG) -> None:
        """Generate and display trading signals"""
        logger.info(f"\n{'='*80}")
        logger.info(f"TRADING SIGNALS")
        logger.info(f"{'='*80}\n")

        signals = self.signal_generator.generate_all_signals()
        filtered_signals = self.signal_generator.filter_signals_by_strength(signals, min_strength)
        ranked_signals = self.signal_generator.rank_signals(filtered_signals)

        logger.info(f"Generated {len(signals)} total signals, {len(ranked_signals)} strong signals\n")

        for i, signal in enumerate(ranked_signals[:10], 1):
            logger.info(f"{i}. {signal.market_title}")
            logger.info(f"   Signal: {signal.predicted_outcome.upper()}")
            logger.info(f"   Confidence: {signal.confidence:.2%}")
            logger.info(f"   Source: {signal.source}")
            logger.info(f"   Execution Price: ${signal.execution_price:.4f}")
            logger.info("")

        return ranked_signals

    def execute_trading_strategy(self, signals: list, max_positions: int = 5) -> None:
        """Execute trading strategy"""
        logger.info(f"\n{'='*80}")
        logger.info(f"EXECUTING TRADING STRATEGY")
        logger.info(f"{'='*80}\n")

        executed = self.executor.execute_multiple_signals(signals, max_positions)
        logger.info(f"Executed {executed} signals\n")

        # Display portfolio
        self.portfolio.print_summary()
        self.risk_manager.print_risk_summary()

    def run_backtest(self, strategy_name: str = "copy_trading") -> None:
        """Run backtest"""
        logger.info(f"\n{'='*80}")
        logger.info(f"RUNNING BACKTEST: {strategy_name.upper()}")
        logger.info(f"{'='*80}\n")

        backtester = Backtester(self.api)

        if strategy_name == "copy_trading":
            results = backtester.run_copy_trading_backtest()
        elif strategy_name == "momentum":
            results = backtester.run_market_momentum_backtest()
        else:
            logger.warning(f"Unknown strategy: {strategy_name}")
            return

        backtester.print_backtest_summary()

    def display_system_status(self) -> None:
        """Display system status"""
        logger.info(f"\n{'='*80}")
        logger.info(f"SYSTEM STATUS")
        logger.info(f"{'='*80}\n")

        # API data
        logger.info(f"API Data:")
        logger.info(f"  Users: {len(self.api.users)}")
        logger.info(f"  Markets: {len(self.api.markets)}")
        logger.info(f"  Trades: {len(self.api.trades)}\n")

        # Portfolio
        self.portfolio.print_summary()

        # Risk
        self.risk_manager.print_risk_summary()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Polymarket Trading System")
    parser.add_argument("--action", default="analysis", 
                       choices=["analysis", "trade", "backtest", "status"],
                       help="Action to perform")
    parser.add_argument("--strategy", default="copy_trading",
                       choices=["copy_trading", "momentum"],
                       help="Trading strategy")
    parser.add_argument("--limit", type=int, default=TOP_USERS_COUNT,
                       help="Limit for top users")
    parser.add_argument("--category", help="Market category filter")
    parser.add_argument("--capital", type=float, default=INITIAL_PORTFOLIO_VALUE,
                       help="Initial capital")

    args = parser.parse_args()

    system = PolymarketTradingSystem(args.capital)

    try:
        if args.action == "analysis":
            system.find_top_traders(args.limit, args.category)
            system.analyze_market_opportunities()
            signals = system.generate_and_display_signals(SignalStrength.MODERATE)

        elif args.action == "trade":
            signals = system.generate_and_display_signals(SignalStrength.STRONG)
            system.execute_trading_strategy(signals, max_positions=5)

        elif args.action == "backtest":
            system.run_backtest(args.strategy)

        elif args.action == "status":
            system.display_system_status()

        logger.info("\n✓ System completed successfully")

    except Exception as e:
        logger.error(f"System error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
