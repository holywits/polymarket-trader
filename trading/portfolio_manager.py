"""
Portfolio and position management
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field
from models.trade import Trade
from utils.helpers import get_timestamp, round_to
from utils.logger import get_logger
from config.settings import (
    INITIAL_PORTFOLIO_VALUE, MAX_POSITION_SIZE,
    BACKTEST_COMMISSION
)
from data.database import get_db

logger = get_logger(__name__)


@dataclass
class Position:
    """Trading position"""
    market_id: str
    outcome: str  # 'yes' or 'no'
    quantity: float
    entry_price: float
    current_price: float = None
    profit_loss: float = 0.0
    position_type: str = "long"  # 'long' or 'short'
    created_at: datetime = field(default_factory=get_timestamp)
    updated_at: datetime = field(default_factory=get_timestamp)

    @property
    def unrealized_pnl(self) -> float:
        """Calculate unrealized PnL"""
        if self.current_price is None:
            return 0
        return self.quantity * (self.current_price - self.entry_price)

    @property
    def unrealized_pnl_percent(self) -> float:
        """Calculate unrealized PnL percentage"""
        if self.entry_price == 0:
            return 0
        return (self.unrealized_pnl / (self.quantity * self.entry_price)) * 100

    @property
    def roi(self) -> float:
        """Return on investment"""
        return self.unrealized_pnl_percent


class PortfolioManager:
    """Manage portfolio of positions"""

    def __init__(self, initial_capital: float = INITIAL_PORTFOLIO_VALUE):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[Trade] = []
        self.portfolio_value_history: List[Tuple[datetime, float]] = []
        self.db = get_db()
        logger.info(f"Portfolio initialized with capital: ${initial_capital:,.2f}")

    @property
    def total_portfolio_value(self) -> float:
        """Calculate total portfolio value"""
        positions_value = sum(
            p.quantity * (p.current_price or p.entry_price)
            for p in self.positions.values()
        )
        return self.cash + positions_value

    @property
    def positions_value(self) -> float:
        """Get total value of all positions"""
        return sum(
            p.quantity * (p.current_price or p.entry_price)
            for p in self.positions.values()
        )

    @property
    def leverage(self) -> float:
        """Calculate current leverage"""
        if self.total_portfolio_value == 0:
            return 0
        return self.positions_value / self.total_portfolio_value

    @property
    def total_unrealized_pnl(self) -> float:
        """Calculate total unrealized PnL"""
        return sum(p.unrealized_pnl for p in self.positions.values())

    def open_position(self, market_id: str, outcome: str, quantity: float,
                     entry_price: float, position_type: str = "long") -> bool:
        """Open a new position"""
        # Check position size limit
        position_value = quantity * entry_price
        commission = position_value * BACKTEST_COMMISSION

        if self.cash < position_value + commission:
            logger.warning(f"Insufficient cash for position. Required: ${position_value + commission:,.2f}, Available: ${self.cash:,.2f}")
            return False

        # Check max position size
        if position_value > self.total_portfolio_value * MAX_POSITION_SIZE:
            logger.warning(f"Position exceeds max size limit")
            return False

        position_key = f"{market_id}_{outcome}"
        position = Position(
            market_id=market_id,
            outcome=outcome,
            quantity=quantity,
            entry_price=entry_price,
            position_type=position_type
        )

        self.positions[position_key] = position
        self.cash -= (position_value + commission)

        logger.info(f"Position opened: {position_key}, Size: {quantity}, Price: ${entry_price}, Commission: ${commission:,.2f}")
        return True

    def close_position(self, market_id: str, outcome: str, exit_price: float) -> Optional[float]:
        """Close an existing position"""
        position_key = f"{market_id}_{outcome}"

        if position_key not in self.positions:
            logger.warning(f"Position not found: {position_key}")
            return None

        position = self.positions[position_key]
        position.current_price = exit_price

        # Calculate PnL
        pnl = position.unrealized_pnl
        commission = position.quantity * exit_price * BACKTEST_COMMISSION

        net_pnl = pnl - commission
        self.cash += position.quantity * exit_price

        logger.info(f"Position closed: {position_key}, PnL: ${net_pnl:,.2f}, Commission: ${commission:,.2f}")

        # Remove position
        del self.positions[position_key]

        return net_pnl

    def update_position_price(self, market_id: str, outcome: str, current_price: float):
        """Update current price for a position"""
        position_key = f"{market_id}_{outcome}"
        if position_key in self.positions:
            self.positions[position_key].current_price = current_price
            self.positions[position_key].updated_at = get_timestamp()

    def update_all_prices(self, market_prices: Dict[str, Dict[str, float]]):
        """Update prices for all positions"""
        for position_key, position in self.positions.items():
            market_id = position.market_id
            outcome = position.outcome
            if market_id in market_prices and outcome in market_prices[market_id]:
                position.current_price = market_prices[market_id][outcome]

    def add_trade(self, trade: Trade):
        """Add trade to history"""
        self.trade_history.append(trade)

    def get_cash(self) -> float:
        """Get available cash"""
        return round_to(self.cash)

    def get_position(self, market_id: str, outcome: str) -> Optional[Position]:
        """Get specific position"""
        position_key = f"{market_id}_{outcome}"
        return self.positions.get(position_key)

    def get_all_positions(self) -> List[Position]:
        """Get all open positions"""
        return list(self.positions.values())

    def record_portfolio_snapshot(self):
        """Record portfolio snapshot"""
        self.portfolio_value_history.append(
            (get_timestamp(), self.total_portfolio_value)
        )

    def get_portfolio_summary(self) -> Dict:
        """Get portfolio summary"""
        return {
            'initial_capital': self.initial_capital,
            'current_cash': self.get_cash(),
            'positions_value': round_to(self.positions_value),
            'total_portfolio_value': round_to(self.total_portfolio_value),
            'total_unrealized_pnl': round_to(self.total_unrealized_pnl),
            'total_return_percent': round_to((self.total_portfolio_value - self.initial_capital) / self.initial_capital * 100),
            'leverage': round_to(self.leverage),
            'open_positions': len(self.positions),
            'total_trades': len(self.trade_history)
        }

    def print_summary(self):
        """Print portfolio summary"""
        summary = self.get_portfolio_summary()
        logger.info("=" * 60)
        logger.info("PORTFOLIO SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Initial Capital:        ${summary['initial_capital']:>15,.2f}")
        logger.info(f"Current Cash:            ${summary['current_cash']:>14,.2f}")
        logger.info(f"Positions Value:         ${summary['positions_value']:>14,.2f}")
        logger.info(f"Total Portfolio Value:   ${summary['total_portfolio_value']:>14,.2f}")
        logger.info(f"Unrealized PnL:          ${summary['total_unrealized_pnl']:>14,.2f}")
        logger.info(f"Return %:                  {summary['total_return_percent']:>13.2f}%")
        logger.info(f"Leverage:                  {summary['leverage']:>13.2f}x")
        logger.info(f"Open Positions:            {summary['open_positions']:>13}")
        logger.info(f"Total Trades:              {summary['total_trades']:>13}")
        logger.info("=" * 60)
