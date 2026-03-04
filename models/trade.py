"""
Trade model
"""
from datetime import datetime
from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class Trade:
    """Trade model"""
    id: str
    user_id: str
    market_id: str
    trade_type: str  # 'buy' or 'sell'
    outcome: str  # 'yes' or 'no'
    amount: float
    prediction: Optional[float]  # Predicted probability
    result: Optional[float]  # Actual result
    profit_loss: Optional[float]
    timestamp: Optional[datetime] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'market_id': self.market_id,
            'trade_type': self.trade_type,
            'outcome': self.outcome,
            'amount': self.amount,
            'prediction': self.prediction,
            'result': self.result,
            'profit_loss': self.profit_loss,
            'timestamp': str(self.timestamp)
        }

    @property
    def is_profitable(self) -> bool:
        """Check if trade is profitable"""
        return self.profit_loss > 0 if self.profit_loss else False

    @property
    def return_percent(self) -> float:
        """Calculate return percentage"""
        if self.amount == 0:
            return 0
        return (self.profit_loss / self.amount) * 100 if self.profit_loss else 0
