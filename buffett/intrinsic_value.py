"""Оценка внутренней стоимости и запас прочности (margin of safety)."""
from __future__ import annotations


def discounted_cash_flow(
    cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float,
    years: int = 10,
) -> float:
    """Двухстадийный DCF.

    ``cash_flow`` растёт с темпом ``growth_rate`` в течение ``years`` лет,
    затем добавляется терминальная стоимость при ``terminal_growth``.
    Всё дисконтируется по ``discount_rate``.
    """
    if years < 1:
        raise ValueError("years должен быть >= 1")
    if cash_flow <= 0:
        raise ValueError("cash_flow должен быть положительным")
    if discount_rate <= 0:
        raise ValueError("discount_rate должен быть положительным")
    if terminal_growth >= discount_rate:
        raise ValueError("terminal_growth должен быть меньше discount_rate")

    present = 0.0
    projected = cash_flow
    for year in range(1, years + 1):
        projected *= 1 + growth_rate
        present += projected / (1 + discount_rate) ** year

    terminal = projected * (1 + terminal_growth) / (discount_rate - terminal_growth)
    present += terminal / (1 + discount_rate) ** years
    return present


def owner_earnings_value(
    owner_earnings: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float,
    years: int = 10,
) -> float:
    """Внутренняя стоимость по owner earnings Баффетта (частный случай DCF)."""
    return discounted_cash_flow(
        owner_earnings, growth_rate, discount_rate, terminal_growth, years
    )


def margin_of_safety(intrinsic_value: float, market_price: float) -> float:
    """Запас прочности как доля от внутренней стоимости: (V - P) / V.

    Положительное значение — цена ниже стоимости (дисконт),
    отрицательное — цена выше стоимости (переоценка).
    """
    if intrinsic_value <= 0:
        raise ValueError("intrinsic_value должен быть положительным")
    return (intrinsic_value - market_price) / intrinsic_value
