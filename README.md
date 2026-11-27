# LASA Guard

Look-Alike / Sound-Alike drug safety workbench.

Synthetic data only. No patient information.

## What this is

Internal tool for scoring medication name confusion risk using domain rules derived from pharmacy bench practice. Pure logic with integer thresholds, phonetic scoring, and combined risk calculation.

## Rules

- Normalize names.
- Compute Levenshtein distance.
- Compute weighted phonetic similarity.
- Derive a combined risk score.
- Map to integer tiers (CLEAR / CAUTION / HIGH).
- HIGH tier requires lead review.
- API records each scoring decision in an in-memory audit log.

## Layout

```
lasa-guard/
├── lasa_guard/
│   ├── domain.py
│   └── api.py
├── tests/
│   └── test_domain.py
├── static/
│   └── index.html
├── requirements.txt
└── README.md
```

## Tests

```bash
pytest
```

## Notes

- Audit log is in-memory only and resets on restart.
- Thresholds and weights are tuned against the golden pair set in the tests.
- Intended for personal portfolio and rule exploration.
