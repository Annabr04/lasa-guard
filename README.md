# LASA Guard

Look-Alike / Sound-Alike drug safety workbench.

Synthetic data only. No patient information.

## What this is

A small, tested tool that scores the risk of confusing two medications and requires lead review when the risk crosses a threshold. Built from pharmacy bench rules.

## Why it exists

Look-alike and sound-alike (LASA) pairs are a known source of medication errors. This project models the check, the risk tiers, and the required lead acknowledgment as pure domain logic with an audit trail.

## Rules (summary)

- Normalize names and NDCs.
- Score similarity with Levenshtein distance plus simple phonetic signals.
- Map the score to an integer risk tier (0 = clear, 1 = caution, 2 = high).
- Tier 2 blocks progress until a lead acknowledgment is recorded.
- Every decision writes an audit entry.

## Project layout

```
lasa-guard/
├── lasa_guard/          # domain + API
│   ├── domain.py        # pure rules
│   ├── models.py
│   └── api.py
├── tests/
│   └── test_domain.py
├── static/
│   └── index.html       # minimal demo UI
├── requirements.txt
└── README.md
```

## Run the demo

```bash
cd lasa-guard
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn lasa_guard.api:app --reload
```

Open http://127.0.0.1:8000

## Tests

```bash
pytest
```

## Status

Domain rules and tests are the core. The API and UI are thin layers so the rules stay easy to inspect and extend.
