import pytest

from buffett.compounding import compound_value


def test_compound_value():
    assert compound_value(100, 0.10, 2) == pytest.approx(121.0)
    assert compound_value(1000, 0.07, 10) == pytest.approx(1967.1513572895665)


def test_zero_years_returns_principal():
    assert compound_value(100, 0.10, 0) == 100.0


def test_negative_principal_raises():
    with pytest.raises(ValueError):
        compound_value(-1, 0.10, 2)


def test_negative_years_raises():
    with pytest.raises(ValueError):
        compound_value(100, 0.10, -1)
