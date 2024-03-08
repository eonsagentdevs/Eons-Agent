import pytest
from eons.signals.regime_age import RegimeAgeSignal
from eons.models import SignalBias
from tests.conftest import make_snap


@pytest.fixture
def sig(): return RegimeAgeSignal()


class TestRegimeAgeSignal:
    def test_zero_age_neutral(self, sig):
        r = sig.compute(make_snap(regime_age_hours=0.0))
        assert abs(r.score - 40.0) < 0.1

    def test_6h_score_50(self, sig):
        r = sig.compute(make_snap(regime_age_hours=6.0))
        assert abs(r.score - 50.0) < 0.1

    def test_24h_score_80(self, sig):
        r = sig.compute(make_snap(regime_age_hours=24.0))
        assert abs(r.score - 80.0) < 0.1
        assert r.bias == SignalBias.BULLISH

    def test_36h_score_80(self, sig):
        r = sig.compute(make_snap(regime_age_hours=36.0))
        assert abs(r.score - 80.0) < 0.1

    def test_48h_score_80(self, sig):
        r = sig.compute(make_snap(regime_age_hours=48.0))
        assert abs(r.score - 80.0) < 0.1

    def test_72h_score_60(self, sig):
        r = sig.compute(make_snap(regime_age_hours=72.0))
        assert abs(r.score - 60.0) < 0.1

    def test_120h_score_30(self, sig):
        r = sig.compute(make_snap(regime_age_hours=120.0))
        assert abs(r.score - 30.0) < 0.1
        assert r.bias == SignalBias.BEARISH

    def test_very_old_min_score(self, sig):
        r = sig.compute(make_snap(regime_age_hours=300.0))
        assert r.score >= 10.0
        assert r.bias == SignalBias.BEARISH

    def test_negative_age_treated_as_zero(self, sig):
        r = sig.compute(make_snap(regime_age_hours=-5.0))
        assert abs(r.score - 40.0) < 0.1

    def test_name(self, sig): assert sig.compute(make_snap()).name == "regime_age"

    def test_meta_age(self, sig):
        r = sig.compute(make_snap(regime_age_hours=24.0))
        assert r.meta["regime_age_hours"] == 24.0

    def test_score_in_range(self, sig):
        for age in [0, 6, 12, 24, 48, 72, 120, 200]:
            r = sig.compute(make_snap(regime_age_hours=float(age)))
            assert 0.0 <= r.score <= 100.0

    def test_strength_in_range(self, sig):
        assert 0.0 <= sig.compute(make_snap()).strength <= 1.0

    def test_peak_confidence_at_24_48h(self, sig):
        r24 = sig.compute(make_snap(regime_age_hours=24.0))
        r48 = sig.compute(make_snap(regime_age_hours=48.0))
        assert r24.score == 80.0
        assert r48.score == 80.0

    def test_old_regime_lower_than_mature(self, sig):
        mature = sig.compute(make_snap(regime_age_hours=36.0))
        old = sig.compute(make_snap(regime_age_hours=100.0))
        assert mature.score > old.score
