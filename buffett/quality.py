"""Оценка качества бизнеса и экономического рва (moat)."""
from __future__ import annotations

from dataclasses import dataclass

from . import metrics
from .models import CompanySnapshot

MOAT_WIDE = "wide"
MOAT_NARROW = "narrow"
MOAT_NONE = "none"


@dataclass(frozen=True)
class MoatAssessment:
    score: int          # 0..100
    level: str          # wide / narrow / none
    reasons: tuple[str, ...]


def moat_level(score: int) -> str:
    """Уровень экономического рва по баллу."""
    if score >= 70:
        return MOAT_WIDE
    if score >= 40:
        return MOAT_NARROW
    return MOAT_NONE


def moat_score(snapshot: CompanySnapshot) -> MoatAssessment:
    """Считает балл экономического рва по прокси-метрикам Баффетта.

    Рубрика (максимум 100):
      - доходность капитала (ROE) .......... до 30
      - стабильность ROE .................... до 15
      - долговая нагрузка ................... до 20
      - чистая маржа ........................ до 15
      - стабильность валовой маржи .......... до 20
    """
    f = snapshot.financials
    score = 0
    reasons: list[str] = []

    roe = metrics.roe(f.net_income, f.equity)
    if roe is None:
        reasons.append("собственный капитал не положительный — ROE не определён")
    elif roe >= 0.20:
        score += 30
        reasons.append(f"высокая доходность капитала (ROE {roe:.0%})")
    elif roe >= 0.15:
        score += 20
        reasons.append(f"хорошая доходность капитала (ROE {roe:.0%})")
    elif roe >= 0.10:
        score += 10
        reasons.append(f"средняя доходность капитала (ROE {roe:.0%})")
    else:
        reasons.append(f"низкая доходность капитала (ROE {roe:.0%})")

    if snapshot.roe_history:
        if all(r >= 0.15 for r in snapshot.roe_history):
            score += 15
            reasons.append("ROE стабильно высокий на истории")
        elif all(r >= 0.10 for r in snapshot.roe_history):
            score += 10
            reasons.append("ROE стабильно положительный")
        elif any(r < 0 for r in snapshot.roe_history):
            reasons.append("в истории были убыточные годы")

    dte = metrics.debt_to_equity(f.total_debt, f.equity)
    if dte is None:
        reasons.append("долговая нагрузка не определена (капитал <= 0)")
    elif dte <= 0.5:
        score += 20
        reasons.append(f"низкий долг (D/E {dte:.2f})")
    elif dte <= 1.0:
        score += 10
        reasons.append(f"умеренный долг (D/E {dte:.2f})")
    else:
        reasons.append(f"высокий долг (D/E {dte:.2f})")

    nm = metrics.net_margin(f.net_income, f.revenue)
    if nm is None:
        reasons.append("выручка не положительная — маржа не определена")
    elif nm >= 0.15:
        score += 15
        reasons.append(f"высокая чистая маржа ({nm:.0%})")
    elif nm >= 0.10:
        score += 10
        reasons.append(f"хорошая чистая маржа ({nm:.0%})")
    elif nm >= 0:
        score += 5
        reasons.append(f"низкая чистая маржа ({nm:.0%})")
    else:
        reasons.append(f"убытки (чистая маржа {nm:.0%})")

    if snapshot.gross_margin_history:
        gm_min = min(snapshot.gross_margin_history)
        gm_max = max(snapshot.gross_margin_history)
        if gm_min >= 0.30 and (gm_max - gm_min) <= 0.05:
            score += 20
            reasons.append("стабильная валовая маржа — признак ценовой власти")
        elif gm_min >= 0.30:
            score += 10
            reasons.append("валовая маржа выше 30% на истории")

    score = max(0, min(100, score))
    return MoatAssessment(score=score, level=moat_level(score), reasons=tuple(reasons))
