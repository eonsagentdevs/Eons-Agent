import pytest
from eons.signals.momentum_decay import MomentumDecaySignal
from eons.models import SignalBias
from tests.conftest import make_snap


@pytest.fixture
def sig(): return MomentumDecaySignal()


class TestMomentumDecaySignal:
    def test_accelerating_momentum_bullish(self, sig):
        # short +3%, long +1% → ratio > 1 → bullish
        snap = make_snap(price_1h=97.09, price_24h=99.01, price_now=100.0)
        r = sig.compute(snap)
        assert r.bias == SignalBias.BULLISH
        assert r.score > 60.0

    def test_decelerating_momentum_lower_score(self, sig):
        # short +0.5%, long +5% → ratio 0.1 → decelerating
        snap = make_snap(price_1h=99.5, price_24h=95.24, price_now=100.0)
        r = sig.compute(snap)
        assert r.score < 65.0

    def test_reversal_within_uptrend_bearish(self, sig):
        # long was up, short now falling → reversal
        snap = make_snap(price_1h=101.0, price_24h=95.24, price_now=100.0)
        r = sig.compute(snap)
        assert r.score < 50.0

    def test_reversal_within_downtrend_bullish(self, sig):
        # long was down, short now rising → bullish reversal
        snap = make_snap(price_1h=99.0, price_24h=104.17, price_now=100.0)
        r = sig.compute(snap)
        assert r.score > 50.0

    def test_zero_price_returns_neutral(self, sig):
        snap = make_snap(price_now=0.0)
        r = sig.compute(snap)
        assert r.score == 50.0

    def test_name(self, sig): assert sig.compute(make_snap()).name == "momentum_decay"

    def test_meta_contains_returns(self, sig):
        r = sig.compute(make_snap())
        assert "short_ret_pct" in r.meta
        assert "long_ret_pct" in r.meta
        assert "ratio" in r.meta

    def test_score_in_range(self, sig):
        snaps = [
            make_snap(price_1h=95.0, price_24h=90.0),
            make_snap(price_1h=105.0, price_24h=110.0),
            make_snap(price_1h=100.0, price_24h=100.0),
        ]
        for snap in snaps:
            r = sig.compute(snap)
            assert 0.0 <= r.score <= 100.0

    def test_strength_in_range(self, sig):
        assert 0.0 <= sig.compute(make_snap()).strength <= 1.0

    def test_flat_prices_neutral(self, sig):
        snap = make_snap(price_1h=100.0, price_24h=100.0, price_now=100.0)
        r = sig.compute(snap)
        assert 40.0 <= r.score <= 65.0

    def test_accelerating_beats_decelerating(self, sig):
        accel = make_snap(price_1h=98.0, price_24h=99.0, price_now=100.0)  # short > long
        decel = make_snap(price_1h=99.5, price_24h=90.0, price_now=100.0)  # short << long
        assert sig.compute(accel).score > sig.compute(decel).score

    def test_strong_acceleration_score_85(self, sig):
        # short +6%, long +2% → ratio 3.0 → score 85
        snap = make_snap(price_1h=94.34, price_24h=98.04, price_now=100.0)
        r = sig.compute(snap)
        assert r.score >= 80.0
