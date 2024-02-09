from dataclasses import dataclass, field
from enum import Enum


class EonsState(str, Enum):
    DORMANT   = "DORMANT"
    AWAKENING = "AWAKENING"
    ASCENDING = "ASCENDING"
    PEAK      = "PEAK"
    DECLINING = "DECLINING"


class SignalBias(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


@dataclass
class EpochSnapshot:
    timestamp: float
    price_1h: float          # price 1 hour ago
    price_4h: float          # price 4 hours ago
    price_24h: float         # price 24 hours ago
    price_7d: float          # price 7 days ago
    price_now: float         # current price
    volume_1h: float         # volume last 1h (USD)
    volume_24h: float        # volume last 24h (USD)
    regime_age_hours: float  # hours since last major trend change (>10% move)
    buy_pressure_1h: float   # buy volume / total volume last 1h (0-1)
    sell_pressure_1h: float  # sell volume / total volume last 1h (0-1)


@dataclass
class SignalResult:
    name: str
    score: float             # 0-100, higher = more bullish/ascending
    bias: SignalBias
    strength: float          # 0-1
    meta: dict = field(default_factory=dict)


@dataclass
class EonsAnalysis:
    eons_index: float
    state: EonsState
    signals: list[SignalResult]
    dominant_signal: str
    bull_confidence: float   # 0-1, fraction of signals in BULLISH bias
