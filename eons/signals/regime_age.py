from ..models import EpochSnapshot, SignalResult, SignalBias
from ..utils.normalizer import clamp


class RegimeAgeSignal:
    """
    Scores the age of the current price regime.

    Very young regimes (< 6h) are uncertain — signal is weak.
    Mature regimes (6–48h) suggest trend is confirmed.
    Old regimes (> 72h) are overdue for reversal — risk increases.

    Score (distance from reversal risk):
      regime_age_hours:
        0–6h    → 40-50  (too fresh, uncertain)
        6–24h   → 50-80  (confirmed trend)
        24–48h  → 80     (peak confidence)
        48–72h  → 80-60  (aging, caution)
        72–120h → 60-30  (overdue)
        >120h   → 30-10  (high reversal risk)

    Note: this signal is agnostic to direction — it measures regime maturity.
    Combined with epoch_drift, it gives directional confidence.
    """

    def compute(self, snap: EpochSnapshot) -> SignalResult:
        age = snap.regime_age_hours

        if age < 0:
            age = 0.0

        if age <= 6:
            score = 40.0 + age / 6.0 * 10.0
        elif age <= 24:
            score = 50.0 + (age - 6.0) / 18.0 * 30.0
        elif age <= 48:
            score = 80.0
        elif age <= 72:
            score = 80.0 - (age - 48.0) / 24.0 * 20.0
        elif age <= 120:
            score = 60.0 - (age - 72.0) / 48.0 * 30.0
        else:
            score = max(10.0, 30.0 - (age - 120.0) / 120.0 * 20.0)

        score = clamp(score, 0.0, 100.0)

        if score >= 60:
            bias = SignalBias.BULLISH
        elif score <= 40:
            bias = SignalBias.BEARISH
        else:
            bias = SignalBias.NEUTRAL

        return SignalResult(
            name="regime_age",
            score=round(score, 2),
            bias=bias,
            strength=round(abs(score - 50) / 50, 3),
            meta={"regime_age_hours": round(age, 1)},
        )
