from buffett import quality

from helpers import make_snapshot


def test_wide_moat_company_scores_high():
    snap = make_snapshot(
        net_income=120,      # ROE 0.30
        equity=400,
        total_debt=100,      # D/E 0.25
        revenue=600,
        gross_profit=300,
        roe_history=(0.25, 0.28, 0.30),
        gross_margin_history=(0.45, 0.47, 0.46),
    )
    res = quality.moat_score(snap)
    assert res.score == 100
    assert res.level == quality.MOAT_WIDE


def test_poor_quality_company_scores_none():
    snap = make_snapshot(
        net_income=5,        # ROE 0.0125
        equity=400,
        total_debt=600,      # D/E 1.5
        revenue=600,
        gross_profit=100,
        roe_history=(0.02, 0.01),
        gross_margin_history=(0.10, 0.11),
    )
    res = quality.moat_score(snap)
    assert res.score < 40
    assert res.level == quality.MOAT_NONE


def test_high_debt_reduces_score():
    low_debt = make_snapshot(total_debt=100, equity=400)
    high_debt = make_snapshot(total_debt=600, equity=400)
    assert quality.moat_score(high_debt).score < quality.moat_score(low_debt).score


def test_moat_level_thresholds():
    assert quality.moat_level(70) == quality.MOAT_WIDE
    assert quality.moat_level(40) == quality.MOAT_NARROW
    assert quality.moat_level(39) == quality.MOAT_NONE


def test_score_is_clamped_to_100():
    snap = make_snapshot(
        net_income=200,
        equity=400,
        total_debt=0,
        revenue=600,
        gross_profit=300,
        roe_history=(0.40, 0.45),
        gross_margin_history=(0.50, 0.51),
    )
    assert quality.moat_score(snap).score <= 100
