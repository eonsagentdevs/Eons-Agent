import pytest
import time
from eons.utils.normalizer import clamp, weighted_average, signal_alignment, epoch_return, momentum_ratio
from eons.utils.cache import EpochSnapshotCache
from tests.conftest import make_snap


class TestClamp:
    def test_within(self): assert clamp(50.0, 0.0, 100.0) == 50.0
    def test_below(self): assert clamp(-5.0, 0.0, 100.0) == 0.0
    def test_above(self): assert clamp(110.0, 0.0, 100.0) == 100.0
    def test_exact_min(self): assert clamp(0.0, 0.0, 100.0) == 0.0
    def test_exact_max(self): assert clamp(100.0, 0.0, 100.0) == 100.0


class TestWeightedAverage:
    def test_equal_weights(self):
        assert weighted_average({"a": 60.0, "b": 40.0}, {"a": 0.5, "b": 0.5}) == 50.0

    def test_empty(self): assert weighted_average({}, {"a": 1.0}) == 50.0
    def test_single(self): assert weighted_average({"a": 75.0}, {"a": 1.0}) == 75.0

    def test_missing_key_ignored(self):
        assert weighted_average({"a": 60.0}, {"a": 0.6, "b": 0.4}) == 60.0


class TestSignalAlignment:
    def test_all_above(self): assert signal_alignment([70.0, 80.0, 90.0]) == 1.0
    def test_none_above(self): assert signal_alignment([30.0, 40.0, 50.0]) == 0.0
    def test_half(self): assert signal_alignment([70.0, 40.0]) == 0.5
    def test_empty(self): assert signal_alignment([]) == 0.0
    def test_custom_threshold(self): assert signal_alignment([55.0, 65.0], threshold=50.0) == 1.0


class TestEpochReturn:
    def test_positive_return(self):
        assert abs(epoch_return(110.0, 100.0) - 10.0) < 1e-9

    def test_negative_return(self):
        assert abs(epoch_return(90.0, 100.0) - (-10.0)) < 1e-9

    def test_zero_past_returns_zero(self):
        assert epoch_return(100.0, 0.0) == 0.0

    def test_flat(self):
        assert epoch_return(100.0, 100.0) == 0.0


class TestMomentumRatio:
    def test_accelerating(self):
        assert momentum_ratio(2.0, 1.0) > 1.0

    def test_decelerating(self):
        assert momentum_ratio(0.5, 1.0) < 1.0

    def test_zero_long_eps_guard(self):
        r = momentum_ratio(1.0, 0.0)
        assert r > 0

    def test_negative_short(self):
        assert momentum_ratio(-1.0, 1.0) < 0


class TestEpochSnapshotCache:
    def test_set_get(self):
        c = EpochSnapshotCache()
        s = make_snap()
        c.set("btc", s)
        assert c.get("btc") is s

    def test_miss(self): assert EpochSnapshotCache().get("x") is None
    def test_size(self):
        c = EpochSnapshotCache()
        c.set("a", make_snap()); c.set("b", make_snap())
        assert c.size() == 2

    def test_invalidate(self):
        c = EpochSnapshotCache()
        c.set("a", make_snap()); c.invalidate("a")
        assert c.get("a") is None

    def test_clear(self):
        c = EpochSnapshotCache()
        c.set("a", make_snap()); c.set("b", make_snap())
        c.clear(); assert c.size() == 0

    def test_keys(self):
        c = EpochSnapshotCache()
        c.set("sol", make_snap()); c.set("eth", make_snap())
        assert set(c.keys()) == {"sol", "eth"}

    def test_ttl_expiry(self):
        c = EpochSnapshotCache(ttl_seconds=0.01)
        c.set("x", make_snap()); time.sleep(0.05)
        assert c.get("x") is None

    def test_invalidate_missing_no_error(self):
        EpochSnapshotCache().invalidate("nonexistent")
