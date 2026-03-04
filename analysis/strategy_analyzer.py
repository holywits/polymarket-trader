"""
Strategy analysis and optimization
"""
from typing import List, Dict, Optional
import numpy as np
from datetime import datetime
from models.trade import Trade
from utils.helpers import (
    calculate_sharpe_ratio, calculate_max_drawdown
)
from utils.logger import get_logger

logger = get_logger(__name__)


class StrategyAnalyzer:
    """Analyze and optimize trading strategies"""

    @staticmethod
    def analyze_trades(trades: List[Trade]) -> Dict:
        """Analyze a list of trades"""
        if not trades:
            return {}

        total_trades = len(trades)
        winning_trades = sum(1 for t in trades if t.is_profitable)
        losing_trades = total_trades - winning_trades

        profits = [t.profit_loss for t in trades if t.profit_loss and t.is_profitable]
        losses = [t.profit_loss for t in trades if t.profit_loss and not t.is_profitable]

        total_profit = sum(profits)
        total_loss = sum(losses)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0

        avg_win = total_profit / len(profits) if profits else 0
        avg_loss = total_loss / len(losses) if losses else 0

        returns = [t.return_percent for t in trades if t.return_percent]

        analysis = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': round(win_rate, 4),
            'total_return': round(total_profit + total_loss, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(-avg_win / avg_loss, 2) if avg_loss != 0 else 0,
            'expectancy': round((win_rate * avg_win) + ((1 - win_rate) * avg_loss), 2),
        }

        if returns:
            analysis['sharpe_ratio'] = calculate_sharpe_ratio(returns)

        return analysis

    @staticmethod
    def backtest_strategy(trades: List[Trade], initial_capital: float = 100000) -> Dict:
        """Backtest a strategy and calculate performance metrics"""
        if not trades:
            return {}

        portfolio_value = initial_capital
        portfolio_values = [portfolio_value]
        cumulative_returns = []

        for trade in trades:
            if trade.profit_loss:
                portfolio_value += trade.profit_loss
                portfolio_values.append(portfolio_value)
                cumulative_returns.append((portfolio_value - initial_capital) / initial_capital)

        if not portfolio_values:
            return {}

        total_return = (portfolio_value - initial_capital) / initial_capital
        total_return_percent = total_return * 100

        analysis = StrategyAnalyzer.analyze_trades(trades)
        analysis['initial_capital'] = initial_capital
        analysis['final_capital'] = round(portfolio_value, 2)
        analysis['total_return_percent'] = round(total_return_percent, 2)
        analysis['max_drawdown'] = calculate_max_drawdown(portfolio_values)

        if cumulative_returns:
            analysis['sharpe_ratio'] = calculate_sharpe_ratio(cumulative_returns)

        return analysis

    @staticmethod
    def optimize_allocation(top_users: List[Dict], capital: float,
                           use_equal_weight: bool = False) -> Dict[str, float]:
        """Optimize capital allocation among top users"""
        if not top_users:
            return {}

        n = len(top_users)
        allocation = {}

        if use_equal_weight:
            # Equal weight allocation
            weight = capital / n
            for user in top_users:
                allocation[user['user_id']] = weight
        else:
            # Weight by Sharpe ratio or win rate
            total_score = sum(user.get('sharpe_ratio', user.get('win_rate', 0.5)) for user in top_users)

            for user in top_users:
                score = user.get('sharpe_ratio', user.get('win_rate', 0.5))
                weight = (score / total_score) * capital
                allocation[user['user_id']] = round(weight, 2)

        return allocation

    @staticmethod
    def calculate_correlation_matrix(users_trades: Dict[str, List[Trade]]) -> Dict:
        """Calculate correlation matrix between different users"""
        user_ids = list(users_trades.keys())
        n = len(user_ids)

        correlation_matrix = {}

        for i, user_id1 in enumerate(user_ids):
            for j, user_id2 in enumerate(user_ids):
                if i == j:
                    correlation_matrix[(user_id1, user_id2)] = 1.0
                    continue

                trades1 = users_trades[user_id1]
                trades2 = users_trades[user_id2]

                # Get market outcomes
                markets1 = {t.market_id: (1 if t.is_profitable else 0) for t in trades1}
                markets2 = {t.market_id: (1 if t.is_profitable else 0) for t in trades2}

                common_markets = set(markets1.keys()) & set(markets2.keys())
                if not common_markets:
                    correlation_matrix[(user_id1, user_id2)] = 0
                    continue

                # Calculate Pearson correlation
                outcomes1 = [markets1[m] for m in common_markets]
                outcomes2 = [markets2[m] for m in common_markets]

                mean1 = np.mean(outcomes1)
                mean2 = np.mean(outcomes2)

                numerator = sum((outcomes1[k] - mean1) * (outcomes2[k] - mean2) for k in range(len(outcomes1)))
                denominator = np.sqrt(
                    sum((outcomes1[k] - mean1) ** 2 for k in range(len(outcomes1))) *
                    sum((outcomes2[k] - mean2) ** 2 for k in range(len(outcomes2)))
                )

                correlation = numerator / denominator if denominator != 0 else 0
                correlation_matrix[(user_id1, user_id2)] = round(correlation, 3)

        return correlation_matrix

    @staticmethod
    def find_market_signals(trades: List[Trade], markets_data: Dict) -> Dict:
        """Find trading signals from market data"""
        signals = {}

        for market_id, market_trades in _group_by_market(trades):
            winning_rate = sum(1 for t in market_trades if t.is_profitable) / len(market_trades)

            if winning_rate > 0.65:
                signals[market_id] = {
                    'signal': 'strong_buy',
                    'confidence': winning_rate,
                    'trades_count': len(market_trades)
                }
            elif winning_rate < 0.35:
                signals[market_id] = {
                    'signal': 'strong_sell',
                    'confidence': 1 - winning_rate,
                    'trades_count': len(market_trades)
                }

        return signals


def _group_by_market(trades: List[Trade]) -> List[tuple]:
    """Group trades by market"""
    markets = {}
    for trade in trades:
        if trade.market_id not in markets:
            markets[trade.market_id] = []
        markets[trade.market_id].append(trade)
    return list(markets.items())
