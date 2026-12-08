"""Итоговая оценка: вердикт BUY / HOLD / AVOID по методике Баффетта."""
from __future__ import annotations

from dataclasses import dataclass

from . import intrinsic_value, metrics, quality
from .models import CompanySnapshot

BUY = "BUY"
HOLD = "HOLD"
AVOID = "AVOID"

DEFAULT_DISCOUNT_RATE = 0.09
DEFAULT_GROWTH_RATE = 0.05
DEFAULT_TERMINAL_GROWTH = 0.03
DEFAULT_MARGIN_OF_SAFETY = 0.25
DEFAULT_YEARS = 10
MAX_DEBT_TO_EQUITY = 1.0


@dataclass(frozen=True)
class Assessment:
    ticker: str
    verdict: str
    moat_score: int
    moat_level: str
    intrinsic_value: float | None
    margin_of_safety: float | None
    reasons: tuple[str, ...]


def evaluate(
    snapshot: CompanySnapshot,
    *,
    discount_rate: float = DEFAULT_DISCOUNT_RATE,
    growth_rate: float = DEFAULT_GROWTH_RATE,
    terminal_growth: float = DEFAULT_TERMINAL_GROWTH,
    required_margin_of_safety: float = DEFAULT_MARGIN_OF_SAFETY,
    years: int = DEFAULT_YEARS,
) -> Assessment:
    """Оценивает компанию и возвращает вердикт.

    Правила (первое совпадение побеждает):
      1. вне круга компетенции .................. AVOID
      2. долг D/E > 1.0 .......................... AVOID (правило №1)
      3. owner earnings <= 0 ..................... AVOID (нет потока)
      4. внутренняя стоимость невычислима ........ AVOID
      5. цена выше стоимости (запас < 0) ......... AVOID
      6. балл рва < 40 ........................... AVOID (нет рва)
      7. балл рва >= 60 и запас >= требуемого .... BUY
      8. иначе ................................... HOLD
    """
    reasons: list[str] = []

    moat = quality.moat_score(snapshot)

    if not snapshot.in_circle_of_competence:
        reasons.append("вне круга компетенции — Баффет не покупает непонятный бизнес")
        return _assessment(snapshot, AVOID, reasons, moat)

    dte = metrics.debt_to_equity(
        snapshot.financials.total_debt, snapshot.financials.equity
    )
    if dte is not None and dte > MAX_DEBT_TO_EQUITY:
        reasons.append(f"высокий долг (D/E {dte:.2f}) — правило №1: не терять деньги")
        return _assessment(snapshot, AVOID, reasons, moat)

    oe = metrics.owner_earnings(
        snapshot.financials.operating_cash_flow, snapshot.financials.capex
    )
    if oe <= 0:
        reasons.append("отрицательный owner earnings — нет денежного потока для оценки")
        return _assessment(snapshot, AVOID, reasons, moat)

    try:
        intrinsic = intrinsic_value.owner_earnings_value(
            oe, growth_rate, discount_rate, terminal_growth, years
        )
    except ValueError as exc:
        reasons.append(f"не удалось оценить внутреннюю стоимость: {exc}")
        return _assessment(snapshot, AVOID, reasons, moat)

    cap = metrics.market_cap(snapshot)
    mos = intrinsic_value.margin_of_safety(intrinsic, cap)

    if mos < 0:
        reasons.append(f"переоценена: запас прочности {mos:.0%}")
        return _assessment(snapshot, AVOID, reasons, moat, intrinsic, mos)

    if moat.score < 40:
        reasons.append("нет экономического рва — это не «прекрасная компания»")
        return _assessment(snapshot, AVOID, reasons, moat, intrinsic, mos)

    if moat.score >= 60 and mos >= required_margin_of_safety:
        reasons.append(f"прекрасная компания с запасом прочности {mos:.0%}")
        return _assessment(snapshot, BUY, reasons, moat, intrinsic, mos)

    reasons.append(
        f"справедливая цена, но недостаточный запас или ров (запас {mos:.0%})"
    )
    return _assessment(snapshot, HOLD, reasons, moat, intrinsic, mos)


def _assessment(
    snapshot: CompanySnapshot,
    verdict: str,
    reasons: list[str],
    moat: quality.MoatAssessment,
    intrinsic: float | None = None,
    mos: float | None = None,
) -> Assessment:
    return Assessment(
        ticker=snapshot.ticker,
        verdict=verdict,
        moat_score=moat.score,
        moat_level=moat.level,
        intrinsic_value=intrinsic,
        margin_of_safety=mos,
        reasons=tuple(reasons),
    )
