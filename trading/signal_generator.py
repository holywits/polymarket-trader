"""
Trading signal generation module
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from api.polymarket_api import get_api
from analysis.user_analytics import UserAnalytics
from models.market import Market
from utils.logger import get_logger
from config.settings import MIN_WINNING_RATE, TOP_USERS_COUNT
import random

logger = get_logger(__name__)


class SignalStrength(Enum):
    """Signal strength levels"""
    WEAK = 0.3
    MODERATE = 0.5
    STRONG = 0.7
    VERY_STRONG = 0.9


@dataclass
class TradingSignal:
    """Trading signal"""
    market_id: str
    market_title: str
    predicted_outcome: str  # 'yes' or 'no'
    confidence: float  # 0-1
    signal_strength: SignalStrength
    source: str  # 'copy_trading', 'market_consensus', 'user_pattern'
    generated_at: datetime
    execution_price: Optional[float] = None

    @property
    def strength_label(self) -> str:
        """Get strength label"""
        if self.confidence >= SignalStrength.VERY_STRONG.value:
            return "VERY_STRONG"
        elif self.confidence >= SignalStrength.STRONG.value:
            return "STRONG"
        elif self.confidence >= SignalStrength.MODERATE.value:
            return "MODERATE"
        else:
            return "WEAK"

    def __str__(self):
        return f"Signal: {self.predicted_outcome.upper()} @ ${self.execution_price:.3f} (Confidence: {self.confidence:.2%}) - {self.strength_label}"


class SignalGenerator:
    """Generate trading signals from various sources"""

    def __init__(self, api=None):
        self.api = api or get_api()
        self.user_analytics = UserAnalytics(self.api)
        self.top_users_cache = []
        self._update_top_users_cache()

    def _update_top_users_cache(self):
        """Update cache of top users"""
        self.top_users_cache = self.user_analytics.find_top_users(
            limit=TOP_USERS_COUNT,
            min_win_rate=MIN_WINNING_RATE
        )
        logger.info(f"Updated top users cache: {len(self.top_users_cache)} users")

    def generate_copy_trading_signals(self, market_id: str) -> List[TradingSignal]:
        """Generate signals from copy trading top users"""
        signals = []
        market = self.api.get_market(market_id)
        if not market:
            return signals

        # Get trades from top users on this market
        user_predictions = {'yes': 0, 'no': 0}
        user_confidence_yes = []
        user_confidence_no = []

        for user_data in self.top_users_cache:
            user_id = user_data['user_id']
            trades = [t for t in self.api.get_user_trades(user_id)
                     if t.market_id == market_id]

            if trades:
                # Use most recent trade
                latest_trade = max(trades, key=lambda t: t.timestamp)
                user_predictions[latest_trade.outcome] += 1

                confidence = latest_trade.prediction or 0.5
                if latest_trade.outcome == 'yes':
                    user_confidence_yes.append(confidence)
                else:
                    user_confidence_no.append(confidence)

        # Calculate consensus
        if sum(user_predictions.values()) > 0:
            for outcome in ['yes', 'no']:
                if user_predictions[outcome] > 0:
                    confidences = user_confidence_yes if outcome == 'yes' else user_confidence_no
                    avg_confidence = sum(confidences) / len(confidences)
                    total_confidence = (user_predictions[outcome] / len(self.top_users_cache)) * avg_confidence

                    if total_confidence > 0.3:
                        signal = TradingSignal(
                            market_id=market_id,
                            market_title=market.title,
                            predicted_outcome=outcome,
                            confidence=min(total_confidence, 0.95),
                            signal_strength=self._get_signal_strength(total_confidence),
                            source='copy_trading',
                            generated_at=datetime.utcnow(),
                            execution_price=market.implied_probability_yes if outcome == 'yes' else market.implied_probability_no
                        )
                        signals.append(signal)

        return signals

    def generate_market_consensus_signals(self) -> List[TradingSignal]:
        """Generate signals from market consensus"""
        signals = []
        markets = self.api.get_markets(status='open')

        for market in markets:
            if market.yes_probability is None:
                continue

            # Strong probability in one direction
            if market.yes_probability > 0.7:
                signal = TradingSignal(
                    market_id=market.id,
                    market_title=market.title,
                    predicted_outcome='yes',
                    confidence=min(market.yes_probability, 0.95),
                    signal_strength=self._get_signal_strength(market.yes_probability),
                    source='market_consensus',
                    generated_at=datetime.utcnow(),
                    execution_price=market.yes_probability
                )
                signals.append(signal)
            elif market.yes_probability < 0.3:
                signal = TradingSignal(
                    market_id=market.id,
                    market_title=market.title,
                    predicted_outcome='no',
                    confidence=min(1 - market.yes_probability, 0.95),
                    signal_strength=self._get_signal_strength(1 - market.yes_probability),
                    source='market_consensus',
                    generated_at=datetime.utcnow(),
                    execution_price=market.no_probability
                )
                signals.append(signal)

        return signals

    def generate_user_pattern_signals(self, user_id: str) -> List[TradingSignal]:
        """Generate signals based on specific user's patterns"""
        signals = []
        user = self.api.get_user(user_id)
        trades = self.api.get_user_trades(user_id)

        if not user or user.win_rate < MIN_WINNING_RATE:
            return signals

        # Analyze recent market activity
        recent_trades = sorted(trades, key=lambda t: t.timestamp, reverse=True)[:10]

        for trade in recent_trades:
            market = self.api.get_market(trade.market_id)
            if not market:
                continue

            # If user has high win rate on this type of market, generate signal
            signal = TradingSignal(
                market_id=trade.market_id,
                market_title=market.title,
                predicted_outcome=trade.outcome,
                confidence=user.win_rate,
                signal_strength=self._get_signal_strength(user.win_rate),
                source=f'user_pattern_{user.name}',
                generated_at=datetime.utcnow(),
                execution_price=trade.prediction
            )
            signals.append(signal)

        return signals

    def generate_all_signals(self) -> List[TradingSignal]:
        """Generate signals from all sources"""
        signals = []

        # Get active markets
        markets = self.api.get_markets(status='open')
        for market in markets[:10]:  # Limit to top 10 markets
            # Copy trading signals
            copy_signals = self.generate_copy_trading_signals(market.id)
            signals.extend(copy_signals)

        # Market consensus signals
        consensus_signals = self.generate_market_consensus_signals()
        signals.extend(consensus_signals)

        # Remove duplicates and combine
        unique_signals = self._combine_signals(signals)

        logger.info(f"Generated {len(unique_signals)} signals from all sources")
        return unique_signals

    def filter_signals_by_strength(self, signals: List[TradingSignal],
                                   min_strength: SignalStrength) -> List[TradingSignal]:
        """Filter signals by minimum strength"""
        return [s for s in signals if s.confidence >= min_strength.value]

    def rank_signals(self, signals: List[TradingSignal]) -> List[TradingSignal]:
        """Rank signals by confidence and strength"""
        return sorted(signals, key=lambda s: s.confidence, reverse=True)

    @staticmethod
    def _get_signal_strength(confidence: float) -> SignalStrength:
        """Determine signal strength from confidence"""
        if confidence >= SignalStrength.VERY_STRONG.value:
            return SignalStrength.VERY_STRONG
        elif confidence >= SignalStrength.STRONG.value:
            return SignalStrength.STRONG
        elif confidence >= SignalStrength.MODERATE.value:
            return SignalStrength.MODERATE
        else:
            return SignalStrength.WEAK

    @staticmethod
    def _combine_signals(signals: List[TradingSignal]) -> List[TradingSignal]:
        """Combine and deduplicate signals"""
        market_signals = {}

        for signal in signals:
            key = f"{signal.market_id}_{signal.predicted_outcome}"
            if key not in market_signals:
                market_signals[key] = []
            market_signals[key].append(signal)

        # Combine signals for same market+outcome
        combined = []
        for key, group in market_signals.items():
            avg_confidence = sum(s.confidence for s in group) / len(group)
            combined_signal = group[0]
            combined_signal.confidence = min(avg_confidence, 0.95)
            combined_signal.source = 'combined'
            combined.append(combined_signal)

        return combined
