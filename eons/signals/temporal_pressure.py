from ..models import EpochSnapshot, SignalResult, SignalBias
from ..utils.normalizer import clamp

VOLUME_THRESHOLD = 500_000.0  # $500k/h = high activity


class TemporalPressureSignal:
    """
    Measures recency-weighted buying vs selling pressure.

    Two components:
      pressure_score  — net buy/sell balance (0-70)
      volume_score    — absolute volume context (0-30)

    High buy pressure + high volume → strong bullish confirmation.
    High sell pressure + high volume → strong bearish signal.
    Low volume → signal is weak regardless of direction.
    """

    def compute(self, snap: EpochSnapshot) -> SignalResult:
        buy  = clamp(snap.buy_pressure_1h, 0.0, 1.0)
        sell = clamp(snap.sell_pressure_1h, 0.0, 1.0)

        total_pressure = buy + sell
        if total_pressure <= 0:
            net_ratio = 0.0
        else:
            net_ratio = (buy - sell) / total_pressure

        pressure_score = (net_ratio + 1.0) / 2.0 * 70.0
        volume_score   = min(snap.volume_1h / VOLUME_THRESHOLD, 1.0) * 30.0
        score = clamp(pressure_score + volume_score, 0.0, 100.0)

        if score >= 60:
            bias = SignalBias.BULLISH
        elif score <= 40:
            bias = SignalBias.BEARISH
        else:
            bias = SignalBias.NEUTRAL

        return SignalResult(
            name="temporal_pressure",
            score=round(score, 2),
            bias=bias,
            strength=round(abs(score - 50) / 50, 3),
            meta={
                "net_ratio": round(net_ratio, 4),
                "volume_1h": snap.volume_1h,
            },
        )
