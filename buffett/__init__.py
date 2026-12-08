"""Методика Уоррена Баффетта для оценки акций.

Основные точки входа:
  - :func:`evaluate` — итоговый вердикт BUY / HOLD / AVOID;
  - :func:`moat_score` — балл экономического рва;
  - :func:`discounted_cash_flow`, :func:`margin_of_safety` — оценка стоимости.
"""
from __future__ import annotations

from .compounding import compound_value
from .evaluator import AVOID, BUY, HOLD, Assessment, evaluate
from .intrinsic_value import (
    discounted_cash_flow,
    margin_of_safety,
    owner_earnings_value,
)
from .models import CompanySnapshot, Financials
from .quality import MoatAssessment, moat_score

__all__ = [
    "AVOID",
    "BUY",
    "HOLD",
    "Assessment",
    "CompanySnapshot",
    "Financials",
    "MoatAssessment",
    "compound_value",
    "discounted_cash_flow",
    "evaluate",
    "margin_of_safety",
    "moat_score",
    "owner_earnings_value",
]

__version__ = "0.1.0"
