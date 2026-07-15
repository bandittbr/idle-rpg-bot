from src.services.capture import catch_probability


def test_probability_bounds():
    p = catch_probability(1.0, 0.4, 1)
    assert 0.0 < p < 1.0


def test_low_hp_boosts_rate():
    hi = catch_probability(0.05, 0.4, 1)
    lo = catch_probability(1.00, 0.4, 1)
    assert hi > lo


def test_higher_rarity_lowers_rate():
    common = catch_probability(0.5, 0.4, 1)
    legendary = catch_probability(0.5, 0.4, 5)
    assert common > legendary


def test_ball_bonus_and_luck_stack():
    base = catch_probability(0.5, 0.4, 2)
    boosted = catch_probability(0.5, 0.4, 2, ball_bonus=2.5, luck_boost=1.5)
    assert boosted > base
