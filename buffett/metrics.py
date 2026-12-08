"""Финансовые коэффициенты, используемые в методике Баффетта.

Функции возвращают ``None``, когда коэффициент не определён
(например, нулевой или отрицательный знаменатель).
"""
from __future__ import annotations

from .models import CompanySnapshot


def roe(net_income: float, equity: float) -> float | None:
    """Return on Equity — доходность собственного капитала."""
    if equity <= 0:
        return None
    return net_income / equity


def roic(net_income: float, equity: float, total_debt: float) -> float | None:
    """ROIC (упрощённо): чистая прибыль на весь инвестированный капитал."""
    invested = equity + total_debt
    if invested <= 0:
        return None
    return net_income / invested


def gross_margin(gross_profit: float, revenue: float) -> float | None:
    """Валовая маржа."""
    if revenue <= 0:
        return None
    return gross_profit / revenue


def net_margin(net_income: float, revenue: float) -> float | None:
    """Чистая маржа."""
    if revenue <= 0:
        return None
    return net_income / revenue


def debt_to_equity(total_debt: float, equity: float) -> float | None:
    """Долговая нагрузка (Debt / Equity)."""
    if equity <= 0:
        return None
    return total_debt / equity


def owner_earnings(operating_cash_flow: float, capex: float) -> float:
    """Owner earnings Баффетта — денежный поток, доступный владельцу.

    Упрощённо: операционный денежный поток минус капитальные затраты.
    """
    return operating_cash_flow - capex


def market_cap(snapshot: CompanySnapshot) -> float:
    """Рыночная капитализация."""
    return snapshot.market_price_per_share * snapshot.shares_outstanding


def fcf_yield(owner_earnings: float, snapshot: CompanySnapshot) -> float | None:
    """Доходность свободного денежного потока к капитализации."""
    cap = market_cap(snapshot)
    if cap <= 0:
        return None
    return owner_earnings / cap
