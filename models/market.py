"""
Market model
"""
from datetime import datetime
from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class Market:
    """Market model"""
    id: str
    title: str
    category: Optional[str]
    description: Optional[str]
    volume: float = 0.0
    liquidity: float = 0.0
    yes_probability: Optional[float] = None
    no_probability: Optional[float] = None
    status: str = "open"
    created_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'category': self.category,
            'description': self.description,
            'volume': self.volume,
            'liquidity': self.liquidity,
            'yes_probability': self.yes_probability,
            'no_probability': self.no_probability,
            'status': self.status,
            'created_at': str(self.created_at),
            'expires_at': str(self.expires_at),
            'resolved_at': str(self.resolved_at)
        }

    @property
    def is_active(self) -> bool:
        """Check if market is active"""
        return self.status == "open"

    @property
    def implied_probability_yes(self) -> float:
        """Get implied probability for YES"""
        if self.yes_probability is None:
            return 0.5
        return self.yes_probability

    @property
    def implied_probability_no(self) -> float:
        """Get implied probability for NO"""
        if self.no_probability is None:
            return 0.5
        return self.no_probability
