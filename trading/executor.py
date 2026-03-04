"""
Trade execution module
"""
from typing import Optional, List
from datetime import datetime
from utils.logger import get_logger
from api.polymarket_api import get_api
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager
from trading.signal_generator import TradingSignal
from config.settings import MIN_TRADE_SIZE, MAX_TRADE_SIZE

logger = get_logger(__name__)


class TradeExecutor:
    """Execute trades based on signals"""

    def __init__(self, portfolio: PortfolioManager, risk_manager: RiskManager, api=None):
        self.portfolio = portfolio
        self.risk_manager = risk_manager
        self.api = api or get_api()
        self.executed_signals = []

    def execute_signal(self, signal: TradingSignal, position_size: Optional[float] = None) -> bool:
        """Execute a trading signal"""
        # Check risk limits
        if self.risk_manager.should_close_positions():
            logger.warning("Risk limits exceeded, not executing signal")
            return False

        market = self.api.get_market(signal.market_id)
        if not market:
            logger.warning(f"Market not found: {signal.market_id}")
            return False

        # Calculate position size
        if position_size is None:
            position_size = self._calculate_position_size(signal)

        if position_size < MIN_TRADE_SIZE or position_size > MAX_TRADE_SIZE:
            logger.warning(f"Position size out of range: ${position_size}")
            return False

        # Get execution price
        execution_price = signal.execution_price or 0.5

        # Open position
        success = self.portfolio.open_position(
            market_id=signal.market_id,
            outcome=signal.predicted_outcome,
            quantity=position_size / execution_price,
            entry_price=execution_price,
            position_type='long'
        )

        if success:
            # Record trade in history
            from models.trade import Trade
            import uuid
            trade = Trade(
                id=str(uuid.uuid4()),
                user_id='system',
                market_id=signal.market_id,
                trade_type='buy',
                outcome=signal.predicted_outcome,
                amount=position_size,
                prediction=execution_price,
                result=None,
                profit_loss=None,
                timestamp=datetime.now()
            )
            self.portfolio.add_trade(trade)
            
            self.executed_signals.append({
                'signal': signal,
                'position_size': position_size,
                'execution_price': execution_price,
                'executed_at': datetime.utcnow()
            })
            logger.info(f"Signal executed: {signal.market_title} - {signal.predicted_outcome}")
            return True

        return False

    def execute_multiple_signals(self, signals: List[TradingSignal], max_positions: int = 5) -> int:
        """Execute multiple signals up to max positions"""
        executed = 0

        for signal in signals:
            if len(self.portfolio.get_all_positions()) >= max_positions:
                logger.info(f"Max positions reached: {max_positions}")
                break

            if self.execute_signal(signal):
                executed += 1

        logger.info(f"Executed {executed} signals")
        return executed

    def close_position(self, market_id: str, outcome: str, exit_price: float) -> bool:
        """Close an open position"""
        position = self.portfolio.get_position(market_id, outcome)
        if not position:
            logger.warning(f"Position not found: {market_id}_{outcome}")
            return False

        pnl = self.portfolio.close_position(market_id, outcome, exit_price)
        logger.info(f"Position closed with PnL: ${pnl:.2f}")
        return True

    def close_all_positions(self, market_prices: dict) -> int:
        """Close all positions at given prices"""
        positions = self.portfolio.get_all_positions()
        closed = 0

        for position in positions:
            if position.market_id in market_prices:
                prices = market_prices[position.market_id]
                if position.outcome in prices:
                    exit_price = prices[position.outcome]
                    if self.close_position(position.market_id, position.outcome, exit_price):
                        closed += 1

        logger.info(f"Closed {closed} positions")
        return closed

    def _calculate_position_size(self, signal: TradingSignal) -> float:
        """Calculate position size based on signal confidence and risk"""
        base_size = self.portfolio.total_portfolio_value * 0.02  # 2% base
        confidence_multiplier = signal.confidence  # 0-1

        # Scale by confidence
        position_size = base_size * (1 + confidence_multiplier)

        # Apply stop loss limit
        max_loss = self.portfolio.total_portfolio_value * 0.01  # 1% max loss
        position_size = min(position_size, max_loss * 10)

        return min(max(position_size, MIN_TRADE_SIZE), MAX_TRADE_SIZE)

    def get_execution_summary(self) -> dict:
        """Get execution summary"""
        return {
            'total_executed': len(self.executed_signals),
            'successful_positions': len(self.portfolio.get_all_positions()),
            'portfolio_value': self.portfolio.total_portfolio_value,
            'cash': self.portfolio.cash,
            'unrealized_pnl': self.portfolio.total_unrealized_pnl
        }
