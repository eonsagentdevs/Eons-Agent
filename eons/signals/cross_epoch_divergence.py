from ..models import EpochSnapshot, SignalResult, SignalBias
from ..utils.normalizer import clamp


class CrossEpochDivergenceSignal:
    """
    Measures divergence between short-term (1h) and long-term (7d) price action.

    High divergence where short > long → recent acceleration (bullish short-term).
    High divergence where short < long → pullback within uptrend (neutral/caution).
    Low divergence → consistent trend alignment.

    divergence = short_return_pct - long_return_pct

    Score:
      divergence > +20%  → 85  (strong short-term breakout)
      divergence 0–+20%  → 50-85
      divergence -10–0%  → 35-50 (mild underperformance)
      divergence < -10%  → 10-35 (significant pullback)
    """

    def compute(self, snap: EpochSnapshot) -> SignalResult:
        if snap.price_now <= 0 or snap.price_1h <= 0 or snap.price_7d <= 0:
            return SignalResult("cross_epoch_divergence", 50.0, SignalBias.NEUTRAL, 0.0,
                                {"divergence_pct": None})

        short_ret = (snap.price_now - snap.price_1h) / snap.price_1h * 100
        long_ret  = (snap.price_now - snap.price_7d) / snap.price_7d * 100
        divergence = short_ret - long_ret

        if divergence >= 20:
            score = 85.0
        elif divergence >= 0:
            score = 50.0 + (divergence / 20.0) * 35.0
        elif divergence >= -10:
            score = 35.0 + ((divergence + 10.0) / 10.0) * 15.0
        else:
            score = max(10.0, 35.0 + divergence / 10.0 * 25.0)

        score = clamp(score, 0.0, 100.0)

        if score >= 60:
            bias = SignalBias.BULLISH
        elif score <= 40:
            bias = SignalBias.BEARISH
        else:
            bias = SignalBias.NEUTRAL

        return SignalResult(
            name="cross_epoch_divergence",
            score=round(score, 2),
            bias=bias,
            strength=round(abs(score - 50) / 50, 3),
            meta={
                "short_ret_pct": round(short_ret, 3),
                "long_ret_pct": round(long_ret, 3),
                "divergence_pct": round(divergence, 3),
            },
        )
