import pytest
from eons.models import EpochSnapshot


def make_snap(**kwargs) -> EpochSnapshot:
    defaults = dict(
        timestamp=1_700_000_000.0,
        price_1h=98.0,
        price_4h=95.0,
        price_24h=90.0,
        price_7d=80.0,
        price_now=100.0,
        volume_1h=300_000.0,
        volume_24h=5_000_000.0,
        regime_age_hours=30.0,
        buy_pressure_1h=0.60,
        sell_pressure_1h=0.40,
    )
    defaults.update(kwargs)
    return EpochSnapshot(**defaults)


@pytest.fixture
def default_snap():
    return make_snap()


@pytest.fixture
def bullish_snap():
    return make_snap(
        price_1h=97.0, price_4h=93.0, price_24h=85.0, price_7d=70.0, price_now=100.0,
        volume_1h=600_000.0, regime_age_hours=24.0,
        buy_pressure_1h=0.75, sell_pressure_1h=0.25,
    )


@pytest.fixture
def bearish_snap():
    return make_snap(
        price_1h=103.0, price_4h=108.0, price_24h=115.0, price_7d=130.0, price_now=100.0,
        volume_1h=200_000.0, regime_age_hours=96.0,
        buy_pressure_1h=0.30, sell_pressure_1h=0.70,
    )
