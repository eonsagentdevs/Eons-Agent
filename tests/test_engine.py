import pytest
from eons.engine import EonsEngine, WEIGHTS, _state_from_index
from eons.models import EonsState, SignalBias
from tests.conftest import make_snap


class TestStateFromIndex:
    def test_peak(self):
        assert _state_from_index(80.0) == EonsState.PEAK
        assert _state_from_index(100.0) == EonsState.PEAK

    def test_ascending(self):
        assert _state_from_index(60.0) == EonsState.ASCENDING
        assert _state_from_index(79.9) == EonsState.ASCENDING

    def test_awakening(self):
        assert _state_from_index(40.0) == EonsState.AWAKENING
        assert _state_from_index(59.9) == EonsState.AWAKENING

    def test_declining(self):
        assert _state_from_index(20.0) == EonsState.DECLINING
        assert _state_from_index(39.9) == EonsState.DECLINING

    def test_dormant(self):
        assert _state_from_index(0.0) == EonsState.DORMANT
        assert _state_from_index(19.9) == EonsState.DORMANT

    def test_boundary_80(self):
        assert _state_from_index(79.99) == EonsState.ASCENDING
        assert _state_from_index(80.0) == EonsState.PEAK

    def test_boundary_40(self):
        assert _state_from_index(39.99) == EonsState.DECLINING
        assert _state_from_index(40.0) == EonsState.AWAKENING


class TestWeights:
    def test_sum_to_one(self):
        assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9

    def test_epoch_drift_highest(self):
        assert WEIGHTS["epoch_drift"] == max(WEIGHTS.values())

    def test_temporal_pressure_lowest(self):
        assert WEIGHTS["temporal_pressure"] == min(WEIGHTS.values())

    def test_five_signals(self):
        assert set(WEIGHTS) == {
            "epoch_drift", "momentum_decay", "regime_age",
            "cross_epoch_divergence", "temporal_pressure",
        }


class TestEonsEngine:
    def setup_method(self): self.engine = EonsEngine()

    def test_returns_analysis(self, default_snap):
        assert self.engine.analyze(default_snap) is not None

    def test_index_in_range(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert 0.0 <= r.eons_index <= 100.0

    def test_bullish_snap_high_state(self, bullish_snap):
        r = self.engine.analyze(bullish_snap)
        assert r.state in (EonsState.ASCENDING, EonsState.PEAK, EonsState.AWAKENING)

    def test_bearish_snap_lower_state(self, bearish_snap):
        r = self.engine.analyze(bearish_snap)
        assert r.state in (EonsState.DORMANT, EonsState.DECLINING, EonsState.AWAKENING)

    def test_five_signals_present(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert {s.name for s in r.signals} == {
            "epoch_drift", "momentum_decay", "regime_age",
            "cross_epoch_divergence", "temporal_pressure",
        }

    def test_dominant_signal_valid(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert r.dominant_signal in WEIGHTS

    def test_confidence_range(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert 0.0 <= r.bull_confidence <= 1.0

    def test_bullish_higher_confidence(self, bullish_snap, bearish_snap):
        rb = self.engine.analyze(bullish_snap)
        rr = self.engine.analyze(bearish_snap)
        assert rb.bull_confidence >= rr.bull_confidence

    def test_grade_matches_index(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert r.state == _state_from_index(r.eons_index)

    def test_deterministic(self, default_snap):
        r1 = self.engine.analyze(default_snap)
        r2 = self.engine.analyze(default_snap)
        assert r1.eons_index == r2.eons_index

    def test_signal_scores_in_range(self, default_snap):
        r = self.engine.analyze(default_snap)
        for s in r.signals:
            assert 0.0 <= s.score <= 100.0

    def test_signal_strengths_in_range(self, default_snap):
        r = self.engine.analyze(default_snap)
        for s in r.signals:
            assert 0.0 <= s.strength <= 1.0

    def test_index_rounded(self, default_snap):
        r = self.engine.analyze(default_snap)
        assert r.eons_index == round(r.eons_index, 2)

    def test_all_rising_prices_bullish(self):
        snap = make_snap(
            price_1h=99.0, price_4h=96.0, price_24h=88.0, price_7d=72.0, price_now=100.0,
            buy_pressure_1h=0.80, sell_pressure_1h=0.20,
            regime_age_hours=24.0, volume_1h=700_000.0,
        )
        r = self.engine.analyze(snap)
        assert r.eons_index > 55

    def test_all_falling_prices_bearish(self):
        snap = make_snap(
            price_1h=102.0, price_4h=107.0, price_24h=118.0, price_7d=135.0, price_now=100.0,
            buy_pressure_1h=0.25, sell_pressure_1h=0.75,
            regime_age_hours=100.0, volume_1h=100_000.0,
        )
        r = self.engine.analyze(snap)
        assert r.eons_index < 45
