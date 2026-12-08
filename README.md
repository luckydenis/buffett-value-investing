# Buffett Value Investing — скилл и python-пакет

DSH-скилл + python-реализация методики Уоррена Баффетта для оценки акций:
круг компетенции, экономический ров, запас прочности, правило «не терять
деньги», долгосрочный горизонт и сложный процент.

Собрано по мотивам статьи Forbes «Прощание оракула: как принципы Уоррена
Баффетта помогли людям зарабатывать».

## Структура

- `SKILL.md` — инструкции скилла для агента (формат DeepSeek Harness).
- `buffett/` — python-пакет с логикой оценки (чистый stdlib, без зависимостей).
- `tests/` — pytest-тесты, проверяющие расчёты и логику вердиктов.

## Установка и тесты

Требуется Python 3.9+ и pytest.

```sh
python -m venv .venv && source .venv/bin/activate
pip install pytest
python -m pytest -q
```

## Быстрый старт

```python
from buffett import evaluate
from buffett.models import CompanySnapshot, Financials

snap = CompanySnapshot(
    ticker="AAA",
    name="Хорошая компания",
    industry="потребительский сектор",
    in_circle_of_competence=True,
    market_price_per_share=100.0,
    shares_outstanding=10.0,
    financials=Financials(
        net_income=120, equity=400, total_debt=100, revenue=600,
        gross_profit=300, operating_cash_flow=150, capex=40,
    ),
    roe_history=(0.28, 0.30),
    gross_margin_history=(0.47, 0.48, 0.49),
)

result = evaluate(snap)
print(result.verdict)          # BUY / HOLD / AVOID
print(result.margin_of_safety) # запас прочности
print(result.moat_score)       # балл экономического рва
for r in result.reasons:
    print(" -", r)
```

## Логика вердикта

1. Вне круга компетенции → `AVOID`.
2. Долг D/E > 1.0 → `AVOID` (правило №1).
3. Owner earnings ≤ 0 → `AVOID`.
4. Внутренняя стоимость невычислима → `AVOID`.
5. Цена выше стоимости (запас < 0) → `AVOID`.
6. Балл рва < 40 → `AVOID` (нет рва).
7. Балл рва ≥ 60 и запас ≥ 25% → `BUY`.
8. Иначе → `HOLD`.

Пороги настраиваются аргументами `evaluate(...)`.

## Дисклеймер

Материал носит образовательный характер и не является инвестиционной
рекомендацией.
