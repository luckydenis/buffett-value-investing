import pytest

from buffett import metrics
from buffett.models import CompanySnapshot, Financials


def test_roe():
    assert metrics.roe(20, 100) == 0.2


def test_roe_nonpositive_equity_is_none():
    assert metrics.roe(20, 0) is None
    assert metrics.roe(20, -50) is None


def test_roic():
    assert metrics.roic(20, 100, 100) == 0.1
    assert metrics.roic(20, 100, -200) is None  # invested <= 0


def test_gross_margin():
    assert metrics.gross_margin(40, 100) == 0.4
    assert metrics.gross_margin(40, 0) is None


def test_net_margin():
    assert metrics.net_margin(15, 100) == 0.15
    assert metrics.net_margin(15, -10) is None


def test_debt_to_equity():
    assert metrics.debt_to_equity(50, 100) == 0.5
    assert metrics.debt_to_equity(0, 100) == 0.0
    assert metrics.debt_to_equity(50, 0) is None


def test_owner_earnings():
    assert metrics.owner_earnings(200, 80) == 120
    assert metrics.owner_earnings(60, 80) == -20


def test_market_cap_and_fcf_yield():
    f = Financials(100, 200, 50, 500, 250, 200, 80)
    snap = CompanySnapshot("T", "T Co", "tech", True, 10.0, 20.0, f)
    assert metrics.market_cap(snap) == 200.0
    assert metrics.fcf_yield(120, snap) == pytest.approx(0.6)
    assert metrics.fcf_yield(120, CompanySnapshot("T", "T", "tech", True, 0.0, 0.0, f)) is None
