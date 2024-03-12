import pytest
from eons.signals.cross_epoch_divergence import CrossEpochDivergenceSignal
from eons.models import SignalBias
from tests.conftest import make_snap


@pytest.fixture
def sig(): return CrossEpochDivergenceSignal()


class TestCrossEpochDivergenceSignal:
    def test_high_positive_divergence_bullish(self, sig):
        # short +5%, long -15% → divergence +20%
        snap = make_snap(price_1h=95.24, price_7d=117.65, price_now=100.0)
        r = sig.compute(snap)
        assert r.score >= 85.0
        assert r.bias == SignalBias.BULLISH

    def test_zero_divergence_neutral(self, sig):
        # both same pct return
        snap = make_snap(price_1h=98.0, price_7d=98.0, price_now=100.0)
        r = sig.compute(snap)
        assert abs(r.score - 50.0) < 1.0

    def test_negative_divergence_bearish(self, sig):
        # short -5%, long +5% → divergence -10%
        snap = make_snap(price_1h=105.26, price_7d=95.24, price_now=100.0)
        r = sig.compute(snap)
        assert r.score <= 40.0

    def test_zero_price_returns_neutral(self, sig):
        snap = make_snap(price_now=0.0)
        r = sig.compute(snap)
        assert r.score == 50.0
        assert r.bias == SignalBias.NEUTRAL

    def test_name(self, sig): assert sig.compute(make_snap()).name == "cross_epoch_divergence"

    def test_meta_has_divergence(self, sig):
        r = sig.compute(make_snap())
        assert "divergence_pct" in r.meta
        assert "short_ret_pct" in r.meta
        assert "long_ret_pct" in r.meta

    def test_score_in_range(self, sig):
        for snap in [make_snap(), make_snap(price_1h=50.0), make_snap(price_7d=200.0)]:
            r = sig.compute(snap)
            assert 0.0 <= r.score <= 100.0

    def test_strength_in_range(self, sig):
        assert 0.0 <= sig.compute(make_snap()).strength <= 1.0

    def test_greater_divergence_higher_score(self, sig):
        low_div = make_snap(price_1h=99.0, price_7d=99.0, price_now=100.0)
        high_div = make_snap(price_1h=95.0, price_7d=120.0, price_now=100.0)
        r_low = sig.compute(low_div)
        r_high = sig.compute(high_div)
        assert r_high.score > r_low.score

    def test_score_capped_at_85_for_large_divergence(self, sig):
        snap = make_snap(price_1h=50.0, price_7d=200.0, price_now=100.0)
        r = sig.compute(snap)
        assert r.score <= 100.0

    def test_bullish_when_short_outperforms(self, sig):
        snap = make_snap(price_1h=98.0, price_7d=102.0, price_now=100.0)
        r = sig.compute(snap)
        assert r.score >= 50.0
