import pytest

from buffett import AVOID, BUY, HOLD, evaluate
from buffett.intrinsic_value import discounted_cash_flow

from helpers import make_snapshot

GROWTH = 0.05
DISCOUNT = 0.09
TERMINAL = 0.03
YEARS = 10


def intrinsic_for(owner_earnings: float) -> float:
    return discounted_cash_flow(owner_earnings, GROWTH, DISCOUNT, TERMINAL, YEARS)


def priced(snapshot, market_cap: float, shares: float = 100.0):
    """Возвращает снимок с заданной капитализацией через цену акции."""
    return make_snapshot(
        net_income=snapshot.financials.net_income,
        equity=snapshot.financials.equity,
        total_debt=snapshot.financials.total_debt,
        revenue=snapshot.financials.revenue,
        gross_profit=snapshot.financials.gross_profit,
        operating_cash_flow=snapshot.financials.operating_cash_flow,
        capex=snapshot.financials.capex,
        in_circle_of_competence=snapshot.in_circle_of_competence,
        market_price_per_share=market_cap / shares,
        shares_outstanding=shares,
        roe_history=snapshot.roe_history,
        gross_margin_history=snapshot.gross_margin_history,
    )


def wonderful_company():
    return make_snapshot(
        net_income=120,
        equity=400,
        total_debt=100,
        revenue=600,
        gross_profit=300,
        operating_cash_flow=150,
        capex=40,
        roe_history=(0.28, 0.30),
        gross_margin_history=(0.47, 0.48, 0.49),
    )


def test_outside_circle_of_competence_is_avoid():
    snap = make_snapshot(in_circle_of_competence=False)
    res = evaluate(snap)
    assert res.verdict == AVOID
    assert any("круг" in r for r in res.reasons)


def test_high_debt_is_avoid():
    snap = make_snapshot(total_debt=600, equity=400)  # D/E = 1.5
    res = evaluate(snap)
    assert res.verdict == AVOID
    assert any("долг" in r for r in res.reasons)


def test_negative_owner_earnings_is_avoid():
    snap = make_snapshot(operating_cash_flow=40, capex=60)
    res = evaluate(snap)
    assert res.verdict == AVOID


def test_overvalued_is_avoid():
    snap = wonderful_company()
    intrinsic = intrinsic_for(110)  # owner earnings = 150 - 40
    res = evaluate(priced(snap, intrinsic * 1.2))
    assert res.verdict == AVOID
    assert res.margin_of_safety < 0


def test_no_moat_is_avoid_even_when_cheap():
    snap = make_snapshot(
        net_income=5, equity=400, total_debt=600, revenue=600, gross_profit=100,
        operating_cash_flow=120, capex=40,
        roe_history=(0.02, 0.01), gross_margin_history=(0.10, 0.11),
    )
    intrinsic = intrinsic_for(80)  # owner earnings = 120 - 40
    res = evaluate(priced(snap, intrinsic * 0.5))
    assert res.verdict == AVOID


def test_wonderful_company_at_discount_is_buy():
    snap = wonderful_company()
    intrinsic = intrinsic_for(110)
    res = evaluate(priced(snap, intrinsic * 0.6))  # запас ~40%
    assert res.verdict == BUY
    assert res.margin_of_safety >= 0.25
    assert res.moat_score >= 60


def test_wonderful_company_at_fair_price_is_hold():
    snap = wonderful_company()
    intrinsic = intrinsic_for(110)
    res = evaluate(priced(snap, intrinsic * 0.9))  # запас ~10%
    assert res.verdict == HOLD


def test_fair_company_at_discount_is_hold():
    # moat score = 50 (narrow), но ниже порога для BUY
    snap = make_snapshot(
        net_income=48, equity=400, total_debt=240, revenue=400, gross_profit=200,
        operating_cash_flow=100, capex=40,
        gross_margin_history=(0.35, 0.36),
    )
    intrinsic = intrinsic_for(60)  # owner earnings = 100 - 40
    res = evaluate(priced(snap, intrinsic * 0.5))
    assert res.verdict == HOLD


def test_assessment_has_all_fields():
    snap = wonderful_company()
    intrinsic = intrinsic_for(110)
    res = evaluate(priced(snap, intrinsic * 0.6))
    assert res.ticker == "AAA"
    assert res.intrinsic_value is not None
    assert res.margin_of_safety is not None
    assert isinstance(res.reasons, tuple) and len(res.reasons) > 0
