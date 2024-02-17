from ..models import EpochSnapshot, SignalResult, SignalBias
from ..utils.normalizer import clamp


class EpochDriftSignal:
    """
    Measures trend persistence across multiple timeframes (1h, 4h, 24h, 7d).

    Each timeframe where price_now > price_past contributes to the score.
    Weighted by recency: 1h(0.40), 4h(0.30), 24h(0.20), 7d(0.10).

    All timeframes bullish → score near 100.
    All timeframes bearish → score near 0.
    Mixed → 40-60 range.
    """

    TIMEFRAME_WEIGHTS = {"1h": 0.40, "4h": 0.30, "24h": 0.20, "7d": 0.10}

    def compute(self, snap: EpochSnapshot) -> SignalResult:
        if snap.price_now <= 0:
            return SignalResult("epoch_drift", 50.0, SignalBias.NEUTRAL, 0.0,
                                {"error": "zero_price"})

        comparisons = {
            "1h":  snap.price_1h,
            "4h":  snap.price_4h,
            "24h": snap.price_24h,
            "7d":  snap.price_7d,
        }

        weighted_score = 0.0
        changes = {}
        for tf, past in comparisons.items():
            if past <= 0:
                contribution = 50.0
            else:
                pct = (snap.price_now - past) / past * 100
                # normalize: +10% → ~75, -10% → ~25, ±50% → near 100/0
                contribution = clamp(50.0 + pct * 2.5, 0.0, 100.0)
            weighted_score += contribution * self.TIMEFRAME_WEIGHTS[tf]
            changes[tf] = round((snap.price_now - past) / past * 100, 2) if past > 0 else 0.0

        score = clamp(weighted_score, 0.0, 100.0)

        if score >= 60:
            bias = SignalBias.BULLISH
        elif score <= 40:
            bias = SignalBias.BEARISH
        else:
            bias = SignalBias.NEUTRAL

        return SignalResult(
            name="epoch_drift",
            score=round(score, 2),
            bias=bias,
            strength=round(abs(score - 50) / 50, 3),
            meta={"price_changes_pct": changes},
        )
