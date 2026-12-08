"""Общие помощники для тестов."""
from __future__ import annotations

from buffett.models import CompanySnapshot, Financials


def make_snapshot(
    *,
    net_income: float = 120.0,
    equity: float = 400.0,
    total_debt: float = 100.0,
    revenue: float = 600.0,
    gross_profit: float = 300.0,
    operating_cash_flow: float = 150.0,
    capex: float = 40.0,
    in_circle_of_competence: bool = True,
    market_price_per_share: float = 50.0,
    shares_outstanding: float = 10.0,
    roe_history: tuple[float, ...] = (),
    gross_margin_history: tuple[float, ...] = (),
) -> CompanySnapshot:
    f = Financials(
        net_income=net_income,
        equity=equity,
        total_debt=total_debt,
        revenue=revenue,
        gross_profit=gross_profit,
        operating_cash_flow=operating_cash_flow,
        capex=capex,
    )
    return CompanySnapshot(
        ticker="AAA",
        name="Good Co",
        industry="consumer",
        in_circle_of_competence=in_circle_of_competence,
        market_price_per_share=market_price_per_share,
        shares_outstanding=shares_outstanding,
        financials=f,
        roe_history=roe_history,
        gross_margin_history=gross_margin_history,
    )
