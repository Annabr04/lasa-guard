"""Domain tests. Golden pairs are public LASA examples only."""

import pytest

from lasa_guard.domain import (
    RiskTier,
    requires_lead_review,
    score_pair,
    normalize_name,
)


@pytest.mark.parametrize(
    "a,b,expected_tier",
    [
        ("hydralazine", "hydroxyzine", RiskTier.HIGH),
        ("vinblastine", "vincristine", RiskTier.HIGH),
        ("prednisone", "prednisolone", RiskTier.HIGH),
        ("celebrex", "celexa", RiskTier.HIGH),
        ("amoxicillin", "penicillin", RiskTier.HIGH),
        ("lisinopril", "metformin", RiskTier.CLEAR),
        ("same", "same", RiskTier.CLEAR),
    ],
)
def test_golden_pairs(a, b, expected_tier):
    result = score_pair(a, b)
    assert result.tier == expected_tier


def test_high_requires_lead():
    score = score_pair("hydralazine", "hydroxyzine")
    assert requires_lead_review(score) is True


def test_clear_does_not_require_lead():
    score = score_pair("lisinopril", "metformin")
    assert requires_lead_review(score) is False


def test_normalize_strips_punctuation():
    assert normalize_name("Hydro-XYZINE 25mg") == "hydroxyzine25mg"
