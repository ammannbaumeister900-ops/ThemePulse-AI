from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas.mainline_decision import MainlineDecisionDetailResponse, MainlineDecisionResponse
from app.services.mainline_decision_service import get_mainline_decision_detail, get_mainline_decision_overview


app = FastAPI(title="AI Mainline Decision Board")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/mainline-decisions", response_model=MainlineDecisionResponse)
def get_mainline_decisions():
    return get_mainline_decision_overview()


@app.get("/api/mainline-decisions/{theme_id}", response_model=MainlineDecisionDetailResponse)
def get_mainline_decision(theme_id: int):
    try:
        return get_mainline_decision_detail(theme_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Decision detail not found") from exc
