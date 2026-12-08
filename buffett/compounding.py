"""Сложный процент — принцип долгосрочного горизонта Баффетта.

«Время — друг прекрасного бизнеса и враг посредственного». Принцип
«покупай и держи» работает за счёт реинвестирования и сложного процента.
"""
from __future__ import annotations


def compound_value(principal: float, annual_return: float, years: float) -> float:
    """Будущая стоимость вклада при сложном проценте.

    ``principal`` — стартовый капитал, ``annual_return`` — годовая доходность
    в долях (0.10 = 10%), ``years`` — срок в годах.
    """
    if principal < 0:
        raise ValueError("principal не может быть отрицательным")
    if years < 0:
        raise ValueError("years не может быть отрицательным")
    return principal * (1 + annual_return) ** years
