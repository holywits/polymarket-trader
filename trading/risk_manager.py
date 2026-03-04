"""
Risk management module
"""
from typing import Dict, Optional
from datetime import datetime, timedelta
from utils.logger import get_logger
from config.settings import (
    MAX_DAILY_LOSS_PERCENT, MAX_DATE_DRAWDOWN_PERCENT,
    STOP_LOSS_PERCENT, TAKE_PROFIT_PERCENT
)

logger = get_logger(__name__)


class RiskManager:
    """Manage portfolio risk"""

    def __init__(self, portfolio_manager):
        self.portfolio = portfolio_manager
        self.daily_loss = 0.0
        self.daily_start_value = portfolio_manager.total_portfolio_value
        self.last_reset = datetime.utcnow()
        self.max_portfolio_value = portfolio_manager.total_portfolio_value
        self.peak_date_value = portfolio_manager.total_portfolio_value

    def reset_daily_tracking(self):
        """Reset daily tracking"""
        self.daily_loss = 0.0
        self.daily_start_value = self.portfolio.total_portfolio_value
        self.last_reset = datetime.utcnow()

    def should_reset_daily(self) -> bool:
        """Check if should reset daily tracking"""
        return (datetime.utcnow() - self.last_reset).days >= 1

    def update_max_values(self):
        """Update maximum portfolio values"""
        current_value = self.portfolio.total_portfolio_value
        if current_value > self.max_portfolio_value:
            self.max_portfolio_value = current_value
        if current_value > self.peak_date_value:
            self.peak_date_value = current_value

    def check_stop_loss(self) -> bool:
        """Check if stop loss is triggered"""
        current_value = self.portfolio.total_portfolio_value
        loss_percent = (self.peak_date_value - current_value) / self.peak_date_value * 100

        if loss_percent > STOP_LOSS_PERCENT:
            logger.warning(f"Stop loss triggered: {loss_percent:.2f}%")
            return True
        return False

    def check_daily_loss_limit(self) -> bool:
        """Check if daily loss limit is exceeded"""
        if self.should_reset_daily():
            self.reset_daily_tracking()

        daily_loss = self.daily_start_value - self.portfolio.total_portfolio_value
        daily_loss_percent = (daily_loss / self.daily_start_value) * 100

        if daily_loss_percent > MAX_DAILY_LOSS_PERCENT:
            logger.warning(f"Daily loss limit exceeded: {daily_loss_percent:.2f}%")
            return True
        return False

    def check_drawdown_limit(self) -> bool:
        """Check if drawdown limit is exceeded"""
        current_value = self.portfolio.total_portfolio_value
        drawdown = (self.max_portfolio_value - current_value) / self.max_portfolio_value * 100

        if drawdown > MAX_DATE_DRAWDOWN_PERCENT:
            logger.warning(f"Drawdown limit exceeded: {drawdown:.2f}%")
            return True
        return False

    def get_position_size_limit(self) -> float:
        """Calculate position size limit based on portfolio"""
        return self.portfolio.total_portfolio_value * 0.05  # Max 5% per position

    def calculate_stop_loss_price(self, entry_price: float) -> float:
        """Calculate stop loss price"""
        return entry_price * (1 - STOP_LOSS_PERCENT / 100)

    def calculate_take_profit_price(self, entry_price: float) -> float:
        """Calculate take profit price"""
        return entry_price * (1 + TAKE_PROFIT_PERCENT / 100)

    def should_close_positions(self) -> bool:
        """Check if all positions should be closed"""
        return (
            self.check_daily_loss_limit() or
            self.check_drawdown_limit() or
            self.check_stop_loss()
        )

    def get_portfolio_risk_summary(self) -> Dict:
        """Get portfolio risk summary"""
        current_value = self.portfolio.total_portfolio_value
        daily_loss = self.daily_start_value - current_value
        daily_loss_percent = (daily_loss / self.daily_start_value) * 100
        drawdown = (self.max_portfolio_value - current_value) / self.max_portfolio_value * 100

        return {
            'current_value': current_value,
            'max_value': self.max_portfolio_value,
            'daily_start_value': self.daily_start_value,
            'daily_loss': daily_loss,
            'daily_loss_percent': daily_loss_percent,
            'daily_loss_limit': MAX_DAILY_LOSS_PERCENT,
            'drawdown_percent': drawdown,
            'drawdown_limit': MAX_DATE_DRAWDOWN_PERCENT,
            'stop_loss_triggered': self.check_stop_loss(),
            'daily_limit_exceeded': daily_loss_percent > MAX_DAILY_LOSS_PERCENT,
            'drawdown_limit_exceeded': drawdown > MAX_DATE_DRAWDOWN_PERCENT
        }

    def print_risk_summary(self):
        """Print risk summary"""
        summary = self.get_portfolio_risk_summary()
        logger.info("=" * 60)
        logger.info("RISK MANAGEMENT SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Current Portfolio Value:  ${summary['current_value']:>14,.2f}")
        logger.info(f"Peak Portfolio Value:     ${summary['max_value']:>14,.2f}")
        logger.info(f"Daily Loss:               ${summary['daily_loss']:>14,.2f}")
        logger.info(f"Daily Loss %:               {summary['daily_loss_percent']:>13.2f}% / {MAX_DAILY_LOSS_PERCENT}%")
        logger.info(f"Drawdown %:                 {summary['drawdown_percent']:>13.2f}% / {MAX_DATE_DRAWDOWN_PERCENT}%")
        logger.info(f"Stop Loss Triggered:       {str(summary['stop_loss_triggered']):>20}")
        logger.info("=" * 60)
