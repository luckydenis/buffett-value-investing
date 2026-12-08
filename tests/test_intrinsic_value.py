import pytest

from buffett.intrinsic_value import (
    discounted_cash_flow,
    margin_of_safety,
    owner_earnings_value,
)


def test_zero_growth_is_positive():
    value = discounted_cash_flow(100, 0.0, 0.10, 0.0, 10)
    assert value > 0


def test_higher_growth_increases_value():
    low = discounted_cash_flow(100, 0.02, 0.10, 0.02, 10)
    high = discounted_cash_flow(100, 0.06, 0.10, 0.02, 10)
    assert high > low


def test_higher_discount_decreases_value():
    cheap = discounted_cash_flow(100, 0.05, 0.08, 0.02, 10)
    dear = discounted_cash_flow(100, 0.05, 0.12, 0.02, 10)
    assert cheap > dear


def test_terminal_growth_must_be_below_discount():
    with pytest.raises(ValueError):
        discounted_cash_flow(100, 0.05, 0.10, 0.10, 10)


def test_nonpositive_cash_flow_raises():
    with pytest.raises(ValueError):
        discounted_cash_flow(0, 0.05, 0.10, 0.02, 10)
    with pytest.raises(ValueError):
        discounted_cash_flow(-10, 0.05, 0.10, 0.02, 10)


def test_years_must_be_positive():
    with pytest.raises(ValueError):
        discounted_cash_flow(100, 0.05, 0.10, 0.02, 0)


def test_margin_of_safety():
    assert margin_of_safety(100, 70) == pytest.approx(0.3)
    assert margin_of_safety(100, 100) == pytest.approx(0.0)
    assert margin_of_safety(100, 120) == pytest.approx(-0.2)


def test_margin_of_safety_nonpositive_intrinsic_raises():
    with pytest.raises(ValueError):
        margin_of_safety(0, 70)


def test_owner_earnings_value_matches_dcf():
    assert owner_earnings_value(100, 0.05, 0.10, 0.03, 10) == discounted_cash_flow(
        100, 0.05, 0.10, 0.03, 10
    )
