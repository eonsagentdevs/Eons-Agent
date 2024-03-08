import pytest
from eons.signals.epoch_drift import EpochDriftSignal
from eons.models import SignalBias
from tests.conftest import make_snap


@pytest.fixture
def sig(): return EpochDriftSignal()


class TestEpochDriftSignal:
    def test_all_rising_max_score(self, sig):
        # price_now 20% above all past prices → all contributions near 100
        snap = make_snap(price_1h=83.0, price_4h=83.0, price_24h=83.0, price_7d=83.0, price_now=100.0)
        r = sig.compute(snap)
        assert r.score > 85.0
        assert r.bias == SignalBias.BULLISH

    def test_all_falling_low_score(self, sig):
        snap = make_snap(price_1h=117.0, price_4h=117.0, price_24h=117.0, price_7d=117.0, price_now=100.0)
        r = sig.compute(snap)
        assert r.score < 15.0
        assert r.bias == SignalBias.BEARISH

    def test_flat_prices_neutral(self, sig):
        snap = make_snap(price_1h=100.0, price_4h=100.0, price_24h=100.0, price_7d=100.0, price_now=100.0)
        r = sig.compute(snap)
        assert abs(r.score - 50.0) < 1.0
        assert r.bias == SignalBias.NEUTRAL

    def test_zero_price_now_returns_neutral(self, sig):
        snap = make_snap(price_now=0.0)
        r = sig.compute(snap)
        assert r.score == 50.0

    def test_1h_weighted_highest(self, sig):
        # only 1h is rising, rest flat
        snap_1h_up = make_snap(price_1h=98.0, price_4h=100.0, price_24h=100.0, price_7d=100.0, price_now=100.0)
        snap_7d_up = make_snap(price_1h=100.0, price_4h=100.0, price_24h=100.0, price_7d=98.0, price_now=100.0)
        r1 = sig.compute(snap_1h_up)
        r7 = sig.compute(snap_7d_up)
        assert r1.score > r7.score  # 1h has higher weight

    def test_name(self, sig): assert sig.compute(make_snap()).name == "epoch_drift"

    def test_meta_has_price_changes(self, sig):
        r = sig.compute(make_snap())
        assert "price_changes_pct" in r.meta
        assert "1h" in r.meta["price_changes_pct"]
        assert "7d" in r.meta["price_changes_pct"]

    def test_score_in_range(self, sig):
        for snap in [make_snap(), make_snap(price_now=200.0), make_snap(price_now=50.0)]:
            r = sig.compute(snap)
            assert 0.0 <= r.score <= 100.0

    def test_strength_in_range(self, sig):
        assert 0.0 <= sig.compute(make_snap()).strength <= 1.0

    def test_bullish_bias_strong_uptrend(self, sig):
        snap = make_snap(price_1h=97.0, price_4h=93.0, price_24h=85.0, price_7d=70.0, price_now=100.0)
        assert sig.compute(snap).bias == SignalBias.BULLISH

    def test_bearish_bias_strong_downtrend(self, sig):
        snap = make_snap(price_1h=104.0, price_4h=110.0, price_24h=120.0, price_7d=140.0, price_now=100.0)
        assert sig.compute(snap).bias == SignalBias.BEARISH

    def test_score_capped_at_100(self, sig):
        snap = make_snap(price_1h=1.0, price_4h=1.0, price_24h=1.0, price_7d=1.0, price_now=100.0)
        assert sig.compute(snap).score <= 100.0

    def test_score_floored_at_0(self, sig):
        snap = make_snap(price_1h=1000.0, price_4h=1000.0, price_24h=1000.0, price_7d=1000.0, price_now=100.0)
        assert sig.compute(snap).score >= 0.0
