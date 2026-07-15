from datetime import datetime, timedelta, timezone
from src.services.energy import current_energy, energy_bar


def test_no_regen_when_full():
    now_minus_1h = datetime.now(tz=timezone.utc) - timedelta(hours=1)
    assert current_energy(100, 100, now_minus_1h) == 100


def test_regen_over_time():
    ago = datetime.now(tz=timezone.utc) - timedelta(minutes=25)  # 5 pts at 300s/pt
    assert current_energy(50, 100, ago) == 55


def test_regen_caps_at_max():
    ago = datetime.now(tz=timezone.utc) - timedelta(hours=10)
    assert current_energy(50, 100, ago) == 100


def test_bar_length():
    assert len(energy_bar(50, 100, width=10)) == 10
