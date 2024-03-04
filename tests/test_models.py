import pytest
from eons.models import EonsState, SignalBias, EpochSnapshot, SignalResult, EonsAnalysis
from tests.conftest import make_snap


class TestEonsState:
    def test_five_states(self): assert len(EonsState) == 5
    def test_str_enum(self): assert EonsState.PEAK == "PEAK"
    def test_all_values(self):
        assert {s.value for s in EonsState} == {"DORMANT", "AWAKENING", "ASCENDING", "PEAK", "DECLINING"}
    def test_distinct(self): assert len(set(EonsState)) == 5


class TestSignalBias:
    def test_three_biases(self): assert len(SignalBias) == 3
    def test_values(self):
        assert SignalBias.BULLISH == "BULLISH"
        assert SignalBias.BEARISH == "BEARISH"
        assert SignalBias.NEUTRAL == "NEUTRAL"


class TestEpochSnapshot:
    def test_default_fields(self):
        s = make_snap()
        assert s.price_now == 100.0
        assert s.buy_pressure_1h == 0.60

    def test_custom_fields(self):
        s = make_snap(regime_age_hours=48.0, volume_1h=1_000_000.0)
        assert s.regime_age_hours == 48.0
        assert s.volume_1h == 1_000_000.0

    def test_all_price_fields(self):
        s = make_snap(price_1h=99.0, price_4h=97.0, price_24h=92.0, price_7d=82.0)
        assert s.price_1h == 99.0
        assert s.price_7d == 82.0


class TestSignalResult:
    def test_creation(self):
        r = SignalResult("epoch_drift", 72.0, SignalBias.BULLISH, 0.44)
        assert r.name == "epoch_drift"
        assert r.score == 72.0

    def test_meta_default(self):
        r = SignalResult("x", 50.0, SignalBias.NEUTRAL, 0.0)
        assert r.meta == {}

    def test_meta_set(self):
        r = SignalResult("x", 50.0, SignalBias.NEUTRAL, 0.0, meta={"ratio": 1.2})
        assert r.meta["ratio"] == 1.2


class TestEonsAnalysis:
    def test_creation(self):
        r = SignalResult("s", 70.0, SignalBias.BULLISH, 0.4)
        a = EonsAnalysis(eons_index=70.0, state=EonsState.ASCENDING,
                         signals=[r], dominant_signal="s", bull_confidence=1.0)
        assert a.eons_index == 70.0
        assert a.state == EonsState.ASCENDING

    def test_confidence_range(self):
        a = EonsAnalysis(eons_index=50.0, state=EonsState.AWAKENING,
                         signals=[], dominant_signal="none", bull_confidence=0.6)
        assert 0.0 <= a.bull_confidence <= 1.0
