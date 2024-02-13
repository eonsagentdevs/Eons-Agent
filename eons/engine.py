from .models import EpochSnapshot, EonsAnalysis, EonsState, SignalBias
from .signals.epoch_drift import EpochDriftSignal
from .signals.momentum_decay import MomentumDecaySignal
from .signals.regime_age import RegimeAgeSignal
from .signals.cross_epoch_divergence import CrossEpochDivergenceSignal
from .signals.temporal_pressure import TemporalPressureSignal

WEIGHTS: dict[str, float] = {
    "epoch_drift":            0.30,
    "momentum_decay":         0.25,
    "regime_age":             0.20,
    "cross_epoch_divergence": 0.15,
    "temporal_pressure":      0.10,
}


def _state_from_index(idx: float) -> EonsState:
    if idx >= 80: return EonsState.PEAK
    if idx >= 60: return EonsState.ASCENDING
    if idx >= 40: return EonsState.AWAKENING
    if idx >= 20: return EonsState.DECLINING
    return EonsState.DORMANT


class EonsEngine:
    def __init__(self) -> None:
        self._signals = {
            "epoch_drift":            EpochDriftSignal(),
            "momentum_decay":         MomentumDecaySignal(),
            "regime_age":             RegimeAgeSignal(),
            "cross_epoch_divergence": CrossEpochDivergenceSignal(),
            "temporal_pressure":      TemporalPressureSignal(),
        }

    def analyze(self, snapshot: EpochSnapshot) -> EonsAnalysis:
        results = {name: sig.compute(snapshot) for name, sig in self._signals.items()}

        total_w = sum(WEIGHTS.values())
        eons_index = sum(r.score * WEIGHTS[n] for n, r in results.items()) / total_w

        signal_list = list(results.values())
        dominant = max(signal_list, key=lambda s: abs(s.score - 50)).name

        bull_count = sum(1 for s in signal_list if s.bias == SignalBias.BULLISH)
        bull_confidence = bull_count / len(signal_list)

        return EonsAnalysis(
            eons_index=round(eons_index, 2),
            state=_state_from_index(eons_index),
            signals=signal_list,
            dominant_signal=dominant,
            bull_confidence=round(bull_confidence, 3),
        )
