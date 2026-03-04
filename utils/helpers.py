"""
Helper utilities
"""
import uuid
import hashlib
import json
from datetime import datetime
from typing import Any, Dict, List
from decimal import Decimal


def generate_id(prefix: str = "") -> str:
    """Generate unique ID"""
    unique_id = str(uuid.uuid4())
    if prefix:
        return f"{prefix}_{unique_id}"
    return unique_id


def hash_address(address: str) -> str:
    """Hash user address"""
    return hashlib.sha256(address.encode()).hexdigest()[:16]


def get_timestamp() -> datetime:
    """Get current timestamp"""
    return datetime.utcnow()


def round_to(value: float, decimals: int = 2) -> float:
    """Round to specified decimal places"""
    return round(value, decimals)


def calculate_win_rate(wins: int, total: int) -> float:
    """Calculate win rate"""
    if total == 0:
        return 0.0
    return round(wins / total, 4)


def calculate_profit_factor(wins: float, losses: float) -> float:
    """Calculate profit factor"""
    if losses == 0:
        return 0
    return round(-wins / losses, 4)


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if not returns or len(returns) < 2:
        return 0.0

    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
    std_dev = variance ** 0.5

    if std_dev == 0:
        return 0.0

    return round((mean_return - risk_free_rate / 252) / (std_dev / (252 ** 0.5)), 4)


def calculate_max_drawdown(prices: List[float]) -> float:
    """Calculate maximum drawdown"""
    if not prices or len(prices) < 2:
        return 0.0

    max_price = prices[0]
    max_drawdown = 0.0

    for price in prices[1:]:
        if price > max_price:
            max_price = price
        drawdown = (max_price - price) / max_price
        if drawdown > max_drawdown:
            max_drawdown = drawdown

    return round(max_drawdown, 4)


def format_dict(data: Dict[str, Any], indent: int = 2) -> str:
    """Format dictionary as JSON string"""
    return json.dumps(data, indent=indent, default=str)


def parse_json(data: str) -> Dict:
    """Parse JSON string to dictionary"""
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return {}


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder for Decimal types"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)
