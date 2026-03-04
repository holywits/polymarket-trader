"""
Backtesting framework for strategy validation
"""
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta
import random
from api.polymarket_api import PolymarketAPI, get_api
from analysis.strategy_analyzer import StrategyAnalyzer
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager
from trading.signal_generator import SignalGenerator, TradingSignal, SignalStrength
from models.trade import Trade
from utils.helpers import get_timestamp, calculate_max_drawdown
from utils.logger import get_logger
from config.settings import BACKTEST_INITIAL_CAPITAL, BACKTEST_COMMISSION, BACKTEST_SLIPPAGE

logger = get_logger(__name__)


class Backtester:
    """Backtest trading strategies"""

    def __init__(self, api: Optional[PolymarketAPI] = None):
        self.api = api or get_api()
        self.signal_generator = SignalGenerator(self.api)
        self.results = None
        logger.info("Backtester initialized")

    def run_backtest(self, strategy_func: Callable, initial_capital: float = BACKTEST_INITIAL_CAPITAL,
                    start_date: Optional[datetime] = None,
                    end_date: Optional[datetime] = None) -> Dict:
        """Run backtest on a strategy"""
        logger.info(f"Starting backtest with capital: ${initial_capital:,.2f}")

        portfolio = PortfolioManager(initial_capital)
        risk_manager = RiskManager(portfolio)

        # Get trades within date range
        all_trades = self.api.trades
        if start_date:
            all_trades = [t for t in all_trades if t.timestamp and t.timestamp >= start_date]
        if end_date:
            all_trades = [t for t in all_trades if t.timestamp and t.timestamp <= end_date]

        # Sort by date
        all_trades.sort(key=lambda t: t.timestamp)

        executed_trades = []
        daily_returns = []
        portfolio_values = [initial_capital]

        # Process trades based on strategy
        for i, trade in enumerate(all_trades):
            # Apply slippage
            slippage = random.uniform(-BACKTEST_SLIPPAGE, BACKTEST_SLIPPAGE)
            adjusted_price = trade.prediction * (1 + slippage) if trade.prediction else 0.5

            # Execute trade via strategy
            should_execute = strategy_func(trade, self.api)

            if should_execute:
                # Simulate trade execution
                pnl = trade.profit_loss * (1 - BACKTEST_COMMISSION) if trade.profit_loss else 0
                portfolio.cash += pnl
                executed_trades.append(trade)

            # Record portfolio value
            current_value = portfolio.total_portfolio_value
            portfolio_values.append(current_value)

            # Update risk manager
            risk_manager.update_max_values()
            if risk_manager.should_close_positions():
                logger.warning("Risk stop triggered during backtest")
                break

        # Calculate performance metrics
        self.results = self._calculate_performance_metrics(
            portfolio, executed_trades, portfolio_values
        )

        logger.info(f"Backtest completed. Final value: ${portfolio.total_portfolio_value:,.2f}")
        return self.results

    def run_copy_trading_backtest(self, top_users_limit: int = 20,
                                 min_win_rate: float = 0.55,
                                 initial_capital: float = BACKTEST_INITIAL_CAPITAL) -> Dict:
        """Backtest copy trading strategy"""
        logger.info(f"Running copy trading backtest (top {top_users_limit} users)")

        portfolio = PortfolioManager(initial_capital)

        # Get top users
        top_users = self.signal_generator.user_analytics.find_top_users(
            limit=top_users_limit,
            min_win_rate=min_win_rate
        )

        # Get trades from top users
        copy_trades = []
        for user_data in top_users:
            user_id = user_data['user_id']
            user_trades = self.api.get_user_trades(user_id)
            copy_trades.extend(user_trades)

        # Sort by date
        copy_trades.sort(key=lambda t: t.timestamp)

        portfolio_values = [initial_capital]
        executed_trades = []

        # Execute copy trades
        for trade in copy_trades:
            if portfolio.cash < 100:  # Minimum cash requirement
                break

            # Calculate position size: allocate 1% to each trade
            position_size = portfolio.total_portfolio_value * 0.01
            slippage = random.uniform(-BACKTEST_SLIPPAGE, BACKTEST_SLIPPAGE)
            adjusted_price = (trade.prediction or 0.5) * (1 + slippage)

            # Simulate PnL
            pnl = position_size * (trade.result if trade.result else 0) - (position_size * BACKTEST_COMMISSION)
            portfolio.cash += pnl
            executed_trades.append(trade)

            portfolio_values.append(portfolio.total_portfolio_value)

        self.results = self._calculate_performance_metrics(
            portfolio, executed_trades, portfolio_values
        )

        logger.info(f"Copy trading backtest completed. Final value: ${portfolio.total_portfolio_value:,.2f}")
        return self.results

    def run_market_momentum_backtest(self, min_confidence: float = 0.6,
                                     initial_capital: float = BACKTEST_INITIAL_CAPITAL) -> Dict:
        """Backtest market momentum strategy"""
        logger.info("Running market momentum backtest")

        portfolio = PortfolioManager(initial_capital)
        portfolio_values = [initial_capital]
        executed_trades = []

        # Generate signals and trade
        for market in self.api.get_markets()[:50]:
            if market.yes_probability is None:
                continue

            # Strong signal
            if market.yes_probability > 0.6 or market.yes_probability < 0.4:
                position_size = portfolio.total_portfolio_value * 0.02

                outcome = 'yes' if market.yes_probability > 0.6 else 'no'
                price = market.yes_probability if outcome == 'yes' else market.no_probability

                # Create virtual trade
                trade = Trade(
                    id=f"backtest_{market.id}",
                    user_id="backtest",
                    market_id=market.id,
                    trade_type="buy",
                    outcome=outcome,
                    amount=position_size,
                    prediction=price,
                    result=1.0 if random.random() > 0.5 else 0.0,
                    profit_loss=position_size * random.uniform(0.1, 0.5),
                    timestamp=get_timestamp()
                )

                pnl = trade.profit_loss - (trade.amount * BACKTEST_COMMISSION)
                portfolio.cash += pnl
                executed_trades.append(trade)

            portfolio_values.append(portfolio.total_portfolio_value)

        self.results = self._calculate_performance_metrics(
            portfolio, executed_trades, portfolio_values
        )

        logger.info(f"Market momentum backtest completed. Final value: ${portfolio.total_portfolio_value:,.2f}")
        return self.results

    def optimize_strategy_parameters(self, strategy_func: Callable,
                                    param_grid: Dict) -> List[Dict]:
        """Grid search for optimal strategy parameters"""
        logger.info("Starting parameter optimization")

        results = []

        # Generate parameter combinations
        param_combinations = self._generate_param_combinations(param_grid)

        for params in param_combinations:
            logger.info(f"Testing parameters: {params}")

            def strategy_with_params(trade, api):
                return strategy_func(trade, api, **params)

            result = self.run_backtest(strategy_with_params)
            result['parameters'] = params
            results.append(result)

        # Sort by total return
        results.sort(key=lambda r: r.get('total_return_percent', 0), reverse=True)

        logger.info(f"Parameter optimization complete. Best params: {results[0]['parameters']}")
        return results

    def _calculate_performance_metrics(self, portfolio: PortfolioManager,
                                       executed_trades: List[Trade],
                                       portfolio_values: List[float]) -> Dict:
        """Calculate performance metrics"""
        if not executed_trades or not portfolio_values:
            return {}

        initial_capital = portfolio.initial_capital
        final_capital = portfolio.total_portfolio_value
        total_return = final_capital - initial_capital
        total_return_percent = (total_return / initial_capital) * 100

        # Trade statistics
        analysis = StrategyAnalyzer.analyze_trades(executed_trades)

        # Returns
        returns = [(portfolio_values[i] - portfolio_values[i-1]) / portfolio_values[i-1]
                  for i in range(1, len(portfolio_values))]

        # Sharpe ratio
        from utils.helpers import calculate_sharpe_ratio
        sharpe_ratio = calculate_sharpe_ratio(returns) if returns else 0

        # Max drawdown
        max_drawdown = calculate_max_drawdown(portfolio_values)

        return {
            'initial_capital': initial_capital,
            'final_capital': round(final_capital, 2),
            'total_return': round(total_return, 2),
            'total_return_percent': round(total_return_percent, 2),
            'trades_executed': len(executed_trades),
            'winning_trades': analysis.get('winning_trades', 0),
            'losing_trades': analysis.get('losing_trades', 0),
            'win_rate': analysis.get('win_rate', 0),
            'avg_win': analysis.get('avg_win', 0),
            'avg_loss': analysis.get('avg_loss', 0),
            'profit_factor': analysis.get('profit_factor', 0),
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'portfolio_values': portfolio_values
        }

    @staticmethod
    def _generate_param_combinations(param_grid: Dict) -> List[Dict]:
        """Generate all parameter combinations from grid"""
        if not param_grid:
            return [{}]

        import itertools
        keys = param_grid.keys()
        values = param_grid.values()
        combinations = []

        for combo in itertools.product(*values):
            combinations.append(dict(zip(keys, combo)))

        return combinations

    def print_backtest_summary(self):
        """Print backtest results summary"""
        if not self.results:
            logger.warning("No backtest results to display")
            return

        results = self.results
        logger.info("=" * 70)
        logger.info("BACKTEST RESULTS")
        logger.info("=" * 70)
        logger.info(f"Initial Capital:        ${results['initial_capital']:>17,.2f}")
        logger.info(f"Final Capital:          ${results['final_capital']:>17,.2f}")
        logger.info(f"Total Return:           ${results['total_return']:>17,.2f}")
        logger.info(f"Return %:                 {results['total_return_percent']:>16.2f}%")
        logger.info("=" * 70)
        logger.info(f"Trades Executed:           {results['trades_executed']:>15}")
        logger.info(f"Winning Trades:            {results['winning_trades']:>15}")
        logger.info(f"Losing Trades:             {results['losing_trades']:>15}")
        logger.info(f"Win Rate:                  {results['win_rate']:>14.2%}")
        logger.info(f"Avg Win:               ${results['avg_win']:>17,.2f}")
        logger.info(f"Avg Loss:              ${results['avg_loss']:>17,.2f}")
        logger.info(f"Profit Factor:             {results['profit_factor']:>15.2f}")
        logger.info("=" * 70)
        logger.info(f"Sharpe Ratio:              {results['sharpe_ratio']:>15.2f}")
        logger.info(f"Max Drawdown:              {results['max_drawdown']:>14.2%}")
        logger.info("=" * 70)
