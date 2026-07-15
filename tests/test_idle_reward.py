from datetime import datetime, timedelta, timezone
from src.services.idle_reward import compute_idle_rewards, MAX_IDLE_SECONDS


def test_zero_when_just_claimed():
    now = datetime.now(tz=timezone.utc)
    r = compute_idle_rewards(1, now, now)
    assert r["xp"] == 0 and r["gold"] == 0


def test_linear_growth():
    now = datetime.now(tz=timezone.utc)
    r1 = compute_idle_rewards(1, now - timedelta(minutes=10), now)
    r2 = compute_idle_rewards(1, now - timedelta(minutes=20), now)
    assert r2["xp"] >= 2 * r1["xp"] - 1


def test_cap_prevents_clock_abuse():
    now = datetime.now(tz=timezone.utc)
    forever_ago = now - timedelta(days=30)
    r = compute_idle_rewards(1, forever_ago, now)
    assert r["elapsed_seconds"] == MAX_IDLE_SECONDS
