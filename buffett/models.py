"""Модели данных для оценки акций по методике Баффетта."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Financials:
    """Годовые финансовые показатели компании.

    Все суммы — в одной валюте и одном масштабе (например, млн руб.).
    """

    net_income: float          # чистая прибыль
    equity: float              # собственный капитал
    total_debt: float          # суммарный долг (обязательства)
    revenue: float             # выручка
    gross_profit: float        # валовая прибыль
    operating_cash_flow: float # операционный денежный поток
    capex: float               # капитальные затраты


@dataclass(frozen=True)
class CompanySnapshot:
    """Снимок компании, подаваемый на оценку.

    ``roe_history`` и ``gross_margin_history`` — история за несколько лет
    (от старого к новому), используется для оценки устойчивости бизнеса.
    """

    ticker: str
    name: str
    industry: str
    in_circle_of_competence: bool  # бизнес понятен инвестору (круг компетенции)
    market_price_per_share: float
    shares_outstanding: float
    financials: Financials
    roe_history: tuple[float, ...] = ()
    gross_margin_history: tuple[float, ...] = ()
    net_income_history: tuple[float, ...] = ()
