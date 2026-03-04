"""
Polymarket API simulation and data generation
"""
import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import asdict
from models.user import User
from models.market import Market
from models.trade import Trade
from utils.helpers import generate_id, get_timestamp
from utils.logger import get_logger
from config.settings import CATEGORIES, SIMULATION_DATA_FILE

logger = get_logger(__name__)


class PolymarketAPI:
    """Simulate Polymarket API for testing"""

    def __init__(self):
        self.users: Dict[str, User] = {}
        self.markets: Dict[str, Market] = {}
        self.trades: List[Trade] = []
        self._generate_sample_data()

    def _generate_sample_data(self):
        """Generate sample data for testing"""
        logger.info("Generating sample market and user data...")

        # Generate users with different win rates
        user_data = [
            ("User_A", 0.65, "politics", 100),
            ("User_B", 0.58, "crypto", 80),
            ("User_C", 0.62, "sports", 120),
            ("User_D", 0.55, "economics", 50),
            ("User_E", 0.70, "crypto", 150),
            ("User_F", 0.52, "sports", 60),
            ("User_G", 0.68, "politics", 110),
            ("User_H", 0.48, "science", 40),
            ("User_I", 0.61, "entertainment", 90),
            ("User_J", 0.75, "crypto", 200),
        ]

        for name, win_rate, category, num_trades in user_data:
            user_id = generate_id("user")
            user = User(
                id=user_id,
                address=f"0x{user_id[:40]}",
                name=name,
                category=category,
                total_trades=num_trades,
                winning_trades=int(num_trades * win_rate),
                losing_trades=int(num_trades * (1 - win_rate)),
                win_rate=win_rate,
                total_profit_loss=random.uniform(100, 5000),
                avg_win=random.uniform(50, 200),
                avg_loss=-random.uniform(20, 100),
                is_followed=win_rate >= 0.60,
                created_at=get_timestamp() - timedelta(days=random.randint(30, 365))
            )
            self.users[user_id] = user
            logger.info(f"Created user {name} with win_rate {win_rate:.2%}")

        # Generate markets
        market_titles = [
            "Will BTC reach $60k by end of year?",
            "Will Trump win 2024 election?",
            "Will ETH outperform BTC in 2024?",
            "Will US GDP grow above 3% in Q2?",
            "Will Tesla stock close above $300?",
            "Will SpaceX reach Mars in 2025?",
            "Will US unemployment stay below 4%?",
            "Will Apple stock hit $200?",
            "Will crypto market cap exceed $5T?",
            "Will Fed raise rates in next FOMC?",
            "Will AI cause mass unemployment by 2030?",
            "Will quantum computers break current encryption?",
            "Will nuclear fusion be commercially viable by 2030?",
            "Will climate target 1.5C be met?",
            "Will Elon Musk become world's first trillionaire?",
        ]

        for title in market_titles:
            market_id = generate_id("market")
            category = random.choice(CATEGORIES)
            market = Market(
                id=market_id,
                title=title,
                category=category,
                description=f"Market for: {title}",
                volume=random.uniform(1000, 100000),
                liquidity=random.uniform(0.01, 0.5),
                yes_probability=random.uniform(0.3, 0.7),
                no_probability=None,  # Will be calculated
                status="open",
                created_at=get_timestamp() - timedelta(days=random.randint(10, 100)),
                expires_at=get_timestamp() + timedelta(days=random.randint(30, 365))
            )
            market.no_probability = 1.0 - market.yes_probability
            self.markets[market_id] = market

        # Generate trades
        for i in range(500):
            user_id = random.choice(list(self.users.keys()))
            market_id = random.choice(list(self.markets.keys()))
            user = self.users[user_id]

            # Determine if this trade wins based on user's win rate
            is_win = random.random() < user.win_rate
            outcome = random.choice(['yes', 'no'])
            amount = random.uniform(50, 1000)

            trade = Trade(
                id=generate_id("trade"),
                user_id=user_id,
                market_id=market_id,
                trade_type=random.choice(['buy', 'sell']),
                outcome=outcome,
                amount=amount,
                prediction=random.uniform(0.3, 0.7),
                result=1.0 if is_win else 0.0,
                profit_loss=amount * random.uniform(0.1, 0.5) if is_win else -amount * random.uniform(0.05, 0.2),
                timestamp=get_timestamp() - timedelta(hours=random.randint(1, 720))
            )
            self.trades.append(trade)

        logger.info(f"Generated {len(self.users)} users, {len(self.markets)} markets, {len(self.trades)} trades")

    def get_users(self, limit: int = 100, min_trades: int = 10) -> List[User]:
        """Get users sorted by win rate"""
        users = [u for u in self.users.values() if u.total_trades >= min_trades]
        users.sort(key=lambda u: u.win_rate, reverse=True)
        return users[:limit]

    def get_user(self, user_id: str) -> Optional[User]:
        """Get specific user"""
        return self.users.get(user_id)

    def get_markets(self, category: Optional[str] = None, status: str = "open") -> List[Market]:
        """Get markets by category and status"""
        markets = [m for m in self.markets.values() if m.status == status]
        if category:
            markets = [m for m in markets if m.category == category]
        return markets

    def get_market(self, market_id: str) -> Optional[Market]:
        """Get specific market"""
        return self.markets.get(market_id)

    def get_user_trades(self, user_id: str) -> List[Trade]:
        """Get trades for a specific user"""
        return [t for t in self.trades if t.user_id == user_id]

    def get_market_trades(self, market_id: str) -> List[Trade]:
        """Get trades for a specific market"""
        return [t for t in self.trades if t.market_id == market_id]

    def place_trade(self, user_id: str, market_id: str, amount: float,
                    outcome: str, trade_type: str = "buy") -> Trade:
        """Place a new trade"""
        trade = Trade(
            id=generate_id("trade"),
            user_id=user_id,
            market_id=market_id,
            trade_type=trade_type,
            outcome=outcome,
            amount=amount,
            prediction=random.uniform(0.3, 0.7),
            result=None,
            profit_loss=None,
            timestamp=get_timestamp()
        )
        self.trades.append(trade)
        logger.info(f"Trade placed: {trade.id}")
        return trade

    def resolve_market(self, market_id: str, outcome: str) -> bool:
        """Resolve a market with a specific outcome"""
        market = self.markets.get(market_id)
        if not market:
            return False

        market.status = "resolved"
        market.resolved_at = get_timestamp()

        # Calculate results for all trades on this market
        market_trades = self.get_market_trades(market_id)
        for trade in market_trades:
            if trade.outcome == outcome:
                trade.result = 1.0
                trade.profit_loss = trade.amount * random.uniform(0.5, 1.5)
            else:
                trade.result = 0.0
                trade.profit_loss = -trade.amount * random.uniform(0.1, 0.3)

        return True

    def get_top_users(self, category: Optional[str] = None, limit: int = 50) -> List[User]:
        """Get top performing users"""
        users = self.get_users()
        if category:
            users = [u for u in users if u.category == category]
        return users[:limit]

    def save_simulation_data(self, filepath: str = str(SIMULATION_DATA_FILE)):
        """Save simulation data to JSON"""
        data = {
            'users': {uid: asdict(u) for uid, u in self.users.items()},
            'markets': {mid: asdict(m) for mid, m in self.markets.items()},
            'trades': [asdict(t) for t in self.trades]
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Simulation data saved to {filepath}")

    def load_simulation_data(self, filepath: str = str(SIMULATION_DATA_FILE)):
        """Load simulation data from JSON"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)

            self.users = {uid: User(**u) for uid, u in data['users'].items()}
            self.markets = {mid: Market(**m) for mid, m in data['markets'].items()}
            self.trades = [Trade(**t) for t in data['trades']]
            logger.info(f"Simulation data loaded from {filepath}")
            return True
        except FileNotFoundError:
            logger.warning(f"Simulation data file not found: {filepath}")
            return False


# Global API instance
_api = None


def get_api() -> PolymarketAPI:
    """Get or create global API instance"""
    global _api
    if _api is None:
        _api = PolymarketAPI()
    return _api
