"""
User model and analytics
"""
from datetime import datetime
from dataclasses import dataclass
from typing import Optional, Dict, List


@dataclass
class User:
    """User model"""
    id: str
    address: str
    name: Optional[str]
    category: Optional[str]
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    total_profit_loss: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    is_followed: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'address': self.address,
            'name': self.name,
            'category': self.category,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': self.win_rate,
            'total_profit_loss': self.total_profit_loss,
            'avg_win': self.avg_win,
            'avg_loss': self.avg_loss,
            'is_followed': self.is_followed,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at)
        }

    @property
    def profit_factor(self) -> float:
        """Calculate profit factor"""
        if self.avg_loss == 0:
            return 0
        return -self.avg_win / self.avg_loss

    @property
    def expectancy(self) -> float:
        """Calculate expectancy per trade"""
        return (self.win_rate * self.avg_win) + ((1 - self.win_rate) * self.avg_loss)
