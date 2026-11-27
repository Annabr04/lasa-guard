"""Pure domain rules for LASA risk scoring.

Synthetic data only. Integer thresholds. No external calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Optional


class RiskTier(IntEnum):
    CLEAR = 0
    CAUTION = 1
    HIGH = 2


@dataclass(frozen=True)
class PairScore:
    name_a: str
    name_b: str
    ndc_a: Optional[str]
    ndc_b: Optional[str]
    distance: int
    phonetic_hit: bool
    tier: RiskTier
    reason: str


def normalize_name(name: str) -> str:
    return "".join(c.lower() for c in name if c.isalnum())


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(min(
                curr[-1] + 1,
                prev[j] + 1,
                prev[j - 1] + cost,
            ))
        prev = curr
    return prev[-1]


def simple_phonetic_key(name: str) -> str:
    """Very small soundex-style key for demo purposes."""
    cleaned = normalize_name(name)
    if not cleaned:
        return ""
    first = cleaned[0]
    rest = cleaned[1:].replace("a", "").replace("e", "").replace("i", "").replace("o", "").replace("u", "")
    return (first + rest)[:4].ljust(4, "0")


def score_pair(
    name_a: str,
    name_b: str,
    ndc_a: Optional[str] = None,
    ndc_b: Optional[str] = None,
) -> PairScore:
    na = normalize_name(name_a)
    nb = normalize_name(name_b)

    if na == nb:
        return PairScore(
            name_a=name_a,
            name_b=name_b,
            ndc_a=ndc_a,
            ndc_b=ndc_b,
            distance=0,
            phonetic_hit=False,
            tier=RiskTier.CLEAR,
            reason="identical names",
        )

    dist = levenshtein(na, nb)
    phonetic = simple_phonetic_key(name_a) == simple_phonetic_key(name_b)

    # Integer thresholds. Common published LASA pairs fall in HIGH.
    if dist <= 4 or phonetic:
        tier = RiskTier.HIGH
        reason = "high similarity or phonetic match"
    elif dist <= 6:
        tier = RiskTier.CAUTION
        reason = "moderate name distance"
    else:
        tier = RiskTier.CLEAR
        reason = "names differ sufficiently"

    return PairScore(
        name_a=name_a,
        name_b=name_b,
        ndc_a=ndc_a,
        ndc_b=ndc_b,
        distance=dist,
        phonetic_hit=phonetic,
        tier=tier,
        reason=reason,
    )


def requires_lead_review(score: PairScore) -> bool:
    return score.tier == RiskTier.HIGH
