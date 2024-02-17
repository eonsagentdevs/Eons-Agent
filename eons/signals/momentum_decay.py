from ..models import EpochSnapshot, SignalResult, SignalBias
from ..utils.normalizer import clamp


class MomentumDecaySignal:
    """
    Detects how quickly recent momentum fades vs. the longer trend.

    Compares short-term (1h) return to medium-term (24h) return.
    If short-term is much weaker than the trend → momentum decaying → bearish.
    If short-term is amplifying the trend → momentum building → bullish.

    ratio = short_return / (|long_return| + epsilon)

    ratio > 1.0  → momentum accelerating (bullish)
    ratio = 1.0  → consistent (neutral-bullish)
    ratio < 0    → momentum reversing (bearish)
    """

    EPS = 1e-6

    def compute(self, snap: EpochSnapshot) -> SignalResult:
        if snap.price_now <= 0 or snap.price_1h <= 0 or snap.price_24h <= 0:
            return SignalResult("momentum_decay", 50.0, SignalBias.NEUTRAL, 0.0,
                                {"ratio": None})

        short_ret = (snap.price_now - snap.price_1h) / snap.price_1h
        long_ret  = (snap.price_now - snap.price_24h) / snap.price_24h

        # same direction check
        same_dir = (short_ret >= 0) == (long_ret >= 0)
        ratio = short_ret / (abs(long_ret) + self.EPS)

        if not same_dir:
            # reversal — bearish if was bullish, bullish if was bearish
            if long_ret > 0:
                score = clamp(30.0 - abs(ratio) * 10, 0.0, 40.0)
            else:
                score = clamp(70.0 + abs(ratio) * 10, 60.0, 100.0)
        else:
            if ratio >= 1.5:
                score = 85.0
            elif ratio >= 1.0:
                score = 65.0 + (ratio - 1.0) / 0.5 * 20.0
            elif ratio >= 0:
                score = 40.0 + ratio / 1.0 * 25.0
            else:
                score = 40.0

        score = clamp(score, 0.0, 100.0)

        if score >= 60:
            bias = SignalBias.BULLISH
        elif score <= 40:
            bias = SignalBias.BEARISH
        else:
            bias = SignalBias.NEUTRAL

        return SignalResult(
            name="momentum_decay",
            score=round(score, 2),
            bias=bias,
            strength=round(abs(score - 50) / 50, 3),
            meta={"short_ret_pct": round(short_ret * 100, 3),
                  "long_ret_pct": round(long_ret * 100, 3),
                  "ratio": round(ratio, 4)},
        )
