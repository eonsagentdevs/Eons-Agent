import pytest
from eons.signals.temporal_pressure import TemporalPressureSignal, VOLUME_THRESHOLD
from eons.models import SignalBias
from tests.conftest import make_snap


@pytest.fixture
def sig(): return TemporalPressureSignal()


class TestTemporalPressureSignal:
    def test_full_buy_high_volume_high_score(self, sig):
        snap = make_snap(buy_pressure_1h=1.0, sell_pressure_1h=0.0, volume_1h=VOLUME_THRESHOLD)
        r = sig.compute(snap)
        assert r.score == 100.0
        assert r.bias == SignalBias.BULLISH

    def test_full_sell_high_volume_low_score(self, sig):
        snap = make_snap(buy_pressure_1h=0.0, sell_pressure_1h=1.0, volume_1h=VOLUME_THRESHOLD)
        r = sig.compute(snap)
        assert r.score == 30.0
        assert r.bias == SignalBias.BEARISH

    def test_balanced_pressure_neutral(self, sig):
        snap = make_snap(buy_pressure_1h=0.5, sell_pressure_1h=0.5, volume_1h=0.0)
        r = sig.compute(snap)
        assert abs(r.score - 35.0) < 0.1

    def test_zero_volume_lowers_score(self, sig):
        high_vol = make_snap(buy_pressure_1h=0.7, sell_pressure_1h=0.3, volume_1h=VOLUME_THRESHOLD)
        no_vol   = make_snap(buy_pressure_1h=0.7, sell_pressure_1h=0.3, volume_1h=0.0)
        assert sig.compute(high_vol).score > sig.compute(no_vol).score

    def test_name(self, sig): assert sig.compute(make_snap()).name == "temporal_pressure"

    def test_meta_net_ratio(self, sig):
        snap = make_snap(buy_pressure_1h=0.8, sell_pressure_1h=0.2)
        r = sig.compute(snap)
        assert "net_ratio" in r.meta
        assert "volume_1h" in r.meta

    def test_score_in_range(self, sig):
        for snap in [make_snap(), make_snap(buy_pressure_1h=1.0, sell_pressure_1h=0.0)]:
            r = sig.compute(snap)
            assert 0.0 <= r.score <= 100.0

    def test_strength_in_range(self, sig):
        assert 0.0 <= sig.compute(make_snap()).strength <= 1.0

    def test_more_buy_pressure_higher_score(self, sig):
        low_buy  = make_snap(buy_pressure_1h=0.3, sell_pressure_1h=0.7, volume_1h=100_000.0)
        high_buy = make_snap(buy_pressure_1h=0.7, sell_pressure_1h=0.3, volume_1h=100_000.0)
        assert sig.compute(high_buy).score > sig.compute(low_buy).score

    def test_bullish_bias_dominant_buys(self, sig):
        snap = make_snap(buy_pressure_1h=0.8, sell_pressure_1h=0.2, volume_1h=300_000.0)
        assert sig.compute(snap).bias == SignalBias.BULLISH

    def test_bearish_bias_dominant_sells(self, sig):
        snap = make_snap(buy_pressure_1h=0.2, sell_pressure_1h=0.8, volume_1h=300_000.0)
        assert sig.compute(snap).bias == SignalBias.BEARISH

    def test_zero_pressure_both_neutral(self, sig):
        snap = make_snap(buy_pressure_1h=0.0, sell_pressure_1h=0.0, volume_1h=0.0)
        r = sig.compute(snap)
        assert r.score >= 0.0

    def test_volume_above_threshold_caps_volume_score(self, sig):
        snap = make_snap(buy_pressure_1h=0.6, sell_pressure_1h=0.4, volume_1h=VOLUME_THRESHOLD * 10)
        r = sig.compute(snap)
        assert r.score <= 100.0
