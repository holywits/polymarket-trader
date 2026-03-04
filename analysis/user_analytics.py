"""
User analytics and performance analysis
"""
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from api.polymarket_api import PolymarketAPI, get_api
from models.user import User
from models.trade import Trade
from utils.helpers import (
    calculate_win_rate, calculate_profit_factor,
    calculate_sharpe_ratio, calculate_max_drawdown
)
from utils.logger import get_logger
from data.database import get_db

logger = get_logger(__name__)


class UserAnalytics:
    """Analyze user performance and behavior"""

    def __init__(self, api: Optional[PolymarketAPI] = None):
        self.api = api or get_api()
        self.db = get_db()

    def analyze_user(self, user_id: str) -> Dict:
        """Comprehensive analysis of a single user"""
        user = self.api.get_user(user_id)
        if not user:
            logger.warning(f"User {user_id} not found")
            return {}

        trades = self.api.get_user_trades(user_id)

        analysis = {
            'user_id': user_id,
            'user_name': user.name,
            'category': user.category,
            'total_trades': len(trades),
            'winning_trades': user.winning_trades,
            'losing_trades': user.losing_trades,
            'win_rate': user.win_rate,
            'total_profit_loss': user.total_profit_loss,
            'avg_win': user.avg_win,
            'avg_loss': user.avg_loss,
            'profit_factor': user.profit_factor,
            'expectancy': user.expectancy,
            'is_followed': user.is_followed
        }

        # Calculate additional metrics
        if trades:
            profits = [t.profit_loss for t in trades if t.profit_loss and t.is_profitable]
            returns = [t.return_percent for t in trades if t.return_percent]

            if returns:
                analysis['sharpe_ratio'] = calculate_sharpe_ratio(returns)
                analysis['cumulative_return'] = sum(returns)
                analysis['max_single_win'] = max(profits) if profits else 0
                analysis['max_single_loss'] = min(profits) if profits else 0

        return analysis

    def find_top_users(self, limit: int = 50, min_trades: int = 10,
                       min_win_rate: float = 0.55,
                       category: Optional[str] = None) -> List[Dict]:
        """Find top performing users"""
        logger.info(f"Finding top {limit} users (min_trades={min_trades}, min_win_rate={min_win_rate})")

        candidates = []
        for user in self.api.get_users(limit=1000):
            if user.total_trades < min_trades or user.win_rate < min_win_rate:
                continue
            if category and user.category != category:
                continue

            analysis = self.analyze_user(user.id)
            candidates.append(analysis)

        # Sort by multiple metrics
        candidates.sort(
            key=lambda u: (
                u['win_rate'],
                u.get('expectancy', 0),
                u.get('profit_factor', 0)
            ),
            reverse=True
        )

        result = candidates[:limit]
        logger.info(f"Found {len(result)} top users")
        return result

    def get_user_trend(self, user_id: str, days: int = 30) -> Dict:
        """Analyze user's recent performance trend"""
        user = self.api.get_user(user_id)
        trades = self.api.get_user_trades(user_id)

        # Filter recent trades
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        recent_trades = [t for t in trades if t.timestamp and t.timestamp > cutoff_date]

        if not recent_trades:
            return {
                'user_id': user_id,
                'recent_win_rate': None,
                'recent_profit_loss': 0,
                'trend': 'insufficient_data'
            }

        recent_wins = sum(1 for t in recent_trades if t.is_profitable)
        recent_loss = sum(t.profit_loss for t in recent_trades if t.profit_loss)

        return {
            'user_id': user_id,
            'user_name': user.name if user else None,
            'days': days,
            'total_recent_trades': len(recent_trades),
            'recent_wins': recent_wins,
            'recent_losses': len(recent_trades) - recent_wins,
            'recent_win_rate': calculate_win_rate(recent_wins, len(recent_trades)),
            'recent_profit_loss': recent_loss,
            'trend': 'up' if recent_wins / len(recent_trades) >= 0.6 else 'down'
        }

    def compare_users(self, user_ids: List[str]) -> List[Dict]:
        """Compare multiple users"""
        comparisons = []
        for user_id in user_ids:
            analysis = self.analyze_user(user_id)
            comparisons.append(analysis)

        comparisons.sort(key=lambda u: u.get('win_rate', 0), reverse=True)
        return comparisons

    def get_category_leaders(self, category: str, limit: int = 10) -> List[Dict]:
        """Get top users in a specific category"""
        leaders = self.find_top_users(limit=limit * 3, category=category)
        return leaders[:limit]

    def find_correlation(self, user_ids: List[str]) -> Dict[Tuple[str, str], float]:
        """Find correlations between users' trades"""
        correlations = {}

        for i, user_id1 in enumerate(user_ids):
            trades1 = self.api.get_user_trades(user_id1)
            market_outcomes1 = {t.market_id: t.outcome for t in trades1}

            for user_id2 in user_ids[i + 1:]:
                trades2 = self.api.get_user_trades(user_id2)
                market_outcomes2 = {t.market_id: t.outcome for t in trades2}

                # Find common markets
                common_markets = set(market_outcomes1.keys()) & set(market_outcomes2.keys())
                if not common_markets:
                    continue

                # Calculate agreement rate
                agreements = sum(
                    1 for m in common_markets
                    if market_outcomes1[m] == market_outcomes2[m]
                )
                correlation = agreements / len(common_markets) if common_markets else 0

                correlations[(user_id1, user_id2)] = correlation

        return correlations
