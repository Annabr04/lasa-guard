"""Thin FastAPI layer over the domain rules with in-memory audit log."""

from datetime import datetime
from typing import List

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from lasa_guard.domain import score_pair, requires_lead_review

app = FastAPI(title="LASA Guard", version="0.2.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

# In-memory audit log (resets on restart)
audit_log: List[dict] = []


class PairRequest(BaseModel):
    name_a: str
    name_b: str
    ndc_a: str | None = None
    ndc_b: str | None = None


class PairResponse(BaseModel):
    name_a: str
    name_b: str
    distance: int
    phonetic_score: float
    tier: int
    tier_name: str
    reason: str
    requires_lead_review: bool
    combined_risk: float


class AuditEntry(BaseModel):
    timestamp: str
    name_a: str
    name_b: str
    tier: int
    requires_lead_review: bool
    combined_risk: float


@app.post("/score", response_model=PairResponse)
def score(req: PairRequest):
    result = score_pair(req.name_a, req.name_b, req.ndc_a, req.ndc_b)
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "name_a": result.name_a,
        "name_b": result.name_b,
        "tier": int(result.tier),
        "requires_lead_review": requires_lead_review(result),
        "combined_risk": result.combined_risk,
    }
    audit_log.append(entry)
    return PairResponse(
        name_a=result.name_a,
        name_b=result.name_b,
        distance=result.distance,
        phonetic_score=result.phonetic_score,
        tier=int(result.tier),
        tier_name=result.tier.name,
        reason=result.reason,
        requires_lead_review=requires_lead_review(result),
        combined_risk=result.combined_risk,
    )


@app.get("/audit", response_model=List[AuditEntry])
def get_audit():
    return audit_log


@app.get("/")
def root():
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")
