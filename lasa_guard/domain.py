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
    phonetic_score: float
    tier: RiskTier
    reason: str
    combined_risk: float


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


def phonetic_key(name: str) -> str:
    """Improved phonetic key with weighted character mapping.

    Uses a simplified Soundex-like encoding with position-aware
    weighting for better discrimination of sound-alike pairs.
    """
    cleaned = normalize_name(name)
    if not cleaned:
        return "0000"

    # Map consonants to groups, preserve first letter
    mapping = {
        'b': '1', 'f': '1', 'p': '1', 'v': '1',
        'c': '2', 'g': '2', 'j': '2', 'k': '2', 'q': '2', 's': '2', 'x': '2', 'z': '2',
        'd': '3', 't': '3',
        'l': '4',
        'm': '5', 'n': '5',
        'r': '6',
    }

    first = cleaned[0]
    encoded = []
    prev = ''
    for c in cleaned[1:]:
        code = mapping.get(c, '')
        if code and code != prev:
            encoded.append(code)
            prev = code
        if len(encoded) >= 3:
            break

    key = first + ''.join(encoded)
    return key.ljust(4, '0')[:4]


def phonetic_similarity(a: str, b: str) -> float:
    """Numerical phonetic similarity score (0.0 to 1.0).

    Combines key equality with a weighted edit-style measure
    on the phonetic representations. Higher = more similar.
    """
    ka = phonetic_key(a)
    kb = phonetic_key(b)
    if ka == kb:
        return 1.0

    # Weighted difference: earlier positions matter more
    weights = [0.5, 0.3, 0.15, 0.05]
    diff = 0.0
    for i in range(4):
        if ka[i] != kb[i]:
            diff += weights[i]
    return max(0.0, 1.0 - diff)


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
            phonetic_score=1.0,
            tier=RiskTier.CLEAR,
            reason="identical names",
            combined_risk=0.0,
        )

    dist = levenshtein(na, nb)
    phon = phonetic_similarity(name_a, name_b)

    # Combined risk: normalized distance contribution + phonetic boost
    max_len = max(len(na), len(nb), 1)
    dist_norm = dist / max_len
    combined = (1.0 - dist_norm) * 0.6 + phon * 0.4

    if combined >= 0.72 or dist <= 3 or phon >= 0.85:
        tier = RiskTier.HIGH
        reason = "high combined similarity or phonetic match"
    elif combined >= 0.45 or dist <= 5:
        tier = RiskTier.CAUTION
        reason = "moderate combined risk"
    else:
        tier = RiskTier.CLEAR
        reason = "names differ sufficiently"

    return PairScore(
        name_a=name_a,
        name_b=name_b,
        ndc_a=ndc_a,
        ndc_b=ndc_b,
        distance=dist,
        phonetic_score=phon,
        tier=tier,
        reason=reason,
        combined_risk=round(combined, 3),
    )


def requires_lead_review(score: PairScore) -> bool:
    return score.tier == RiskTier.HIGH
