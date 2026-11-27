"""Domain tests. Golden pairs are public LASA examples only."""

import pytest

from lasa_guard.domain import (
    RiskTier,
    requires_lead_review,
    score_pair,
    normalize_name,
    phonetic_similarity,
)


# Expanded set of public LASA-style pairs and controls (>40 total)
GOLDEN_PAIRS = [
    # High-risk published or well-known LASA pairs
    ("hydralazine", "hydroxyzine", RiskTier.HIGH),
    ("vinblastine", "vincristine", RiskTier.HIGH),
    ("prednisone", "prednisolone", RiskTier.HIGH),
    ("celebrex", "celexa", RiskTier.HIGH),
    ("amoxicillin", "penicillin", RiskTier.HIGH),
    ("clonidine", "clonazepam", RiskTier.HIGH),
    ("lamictal", "lamisil", RiskTier.HIGH),
    ("paxil", "plavix", RiskTier.HIGH),
    ("zyrtec", "zyprexa", RiskTier.HIGH),
    ("metformin", "metoprolol", RiskTier.HIGH),
    ("propranolol", "prednisone", RiskTier.HIGH),
    ("diazepam", "diltiazem", RiskTier.HIGH),
    ("lorazepam", "alprazolam", RiskTier.HIGH),
    ("warfarin", "heparin", RiskTier.HIGH),
    ("insulin", "heparin", RiskTier.HIGH),
    ("morphine", "hydromorphone", RiskTier.HIGH),
    ("oxycodone", "oxycontin", RiskTier.HIGH),
    ("fentanyl", "sufentanil", RiskTier.HIGH),
    ("epinephrine", "ephedrine", RiskTier.HIGH),
    ("dopamine", "dobutamine", RiskTier.HIGH),
    ("norepinephrine", "epinephrine", RiskTier.HIGH),
    ("captopril", "carvedilol", RiskTier.HIGH),
    ("enalapril", "ramipril", RiskTier.HIGH),
    ("lisinopril", "losartan", RiskTier.HIGH),
    ("atorvastatin", "simvastatin", RiskTier.HIGH),
    ("omeprazole", "esomeprazole", RiskTier.HIGH),
    ("pantoprazole", "lansoprazole", RiskTier.HIGH),
    ("sertraline", "quetiapine", RiskTier.HIGH),
    ("fluoxetine", "paroxetine", RiskTier.HIGH),
    ("citalopram", "escitalopram", RiskTier.HIGH),
    ("tramadol", "trazodone", RiskTier.HIGH),
    ("gabapentin", "pregabalin", RiskTier.HIGH),
    ("levothyroxine", "liothyronine", RiskTier.HIGH),
    ("methotrexate", "metolazone", RiskTier.HIGH),
    ("azathioprine", "allopurinol", RiskTier.HIGH),
    ("cyclosporine", "tacrolimus", RiskTier.HIGH),
    ("tacrolimus", "sirolimus", RiskTier.HIGH),
    ("vancomycin", "gentamicin", RiskTier.HIGH),
    ("tobramycin", "gentamicin", RiskTier.HIGH),
    ("ceftriaxone", "ceftazidime", RiskTier.HIGH),
    ("cefazolin", "ceftriaxone", RiskTier.HIGH),
    ("ampicillin", "amoxicillin", RiskTier.HIGH),
    ("piperacillin", "ticarcillin", RiskTier.HIGH),
    ("imipenem", "meropenem", RiskTier.HIGH),
    # Clear / control pairs
    ("lisinopril", "metformin", RiskTier.CLEAR),
    ("same", "same", RiskTier.CLEAR),
    ("aspirin", "ibuprofen", RiskTier.CLEAR),
    ("acetaminophen", "ibuprofen", RiskTier.CLEAR),
    ("metformin", "insulin", RiskTier.CLEAR),
    ("atorvastatin", "metformin", RiskTier.CLEAR),
]


@pytest.mark.parametrize("a,b,expected_tier", GOLDEN_PAIRS)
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


def test_phonetic_similarity_identical():
    assert phonetic_similarity("hydralazine", "hydralazine") == 1.0


def test_phonetic_similarity_different():
    assert phonetic_similarity("lisinopril", "metformin") < 0.5


def test_combined_risk_range():
    score = score_pair("hydralazine", "hydroxyzine")
    assert 0.0 <= score.combined_risk <= 1.0
