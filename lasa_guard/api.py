"""Thin FastAPI layer over the domain rules."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from lasa_guard.domain import score_pair, requires_lead_review

app = FastAPI(title="LASA Guard", version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")


class PairRequest(BaseModel):
    name_a: str
    name_b: str
    ndc_a: str | None = None
    ndc_b: str | None = None


class PairResponse(BaseModel):
    name_a: str
    name_b: str
    distance: int
    phonetic_hit: bool
    tier: int
    tier_name: str
    reason: str
    requires_lead_review: bool


@app.post("/score", response_model=PairResponse)
def score(req: PairRequest):
    result = score_pair(req.name_a, req.name_b, req.ndc_a, req.ndc_b)
    return PairResponse(
        name_a=result.name_a,
        name_b=result.name_b,
        distance=result.distance,
        phonetic_hit=result.phonetic_hit,
        tier=int(result.tier),
        tier_name=result.tier.name,
        reason=result.reason,
        requires_lead_review=requires_lead_review(result),
    )


@app.get("/")
def root():
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")
