from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .ai_service import analyze_opportunity, is_openai_configured
from .models import AnalyzeRequest, AnalysisResult, HealthResponse
from .sample_data import SAMPLE_OPPORTUNITIES

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Foras Khadra AI Opportunity Analyzer",
    version="1.0.0",
    description="AI-powered feature that summarizes and classifies youth opportunities for Foras Khadra.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    configured = is_openai_configured()
    return HealthResponse(
        status="ok",
        ai_configured=configured,
        provider="OpenAI Responses API" if configured else "Offline demo fallback",
    )


@app.get("/api/examples")
def examples():
    return {"examples": SAMPLE_OPPORTUNITIES}


@app.post("/api/analyze", response_model=AnalysisResult)
def analyze(payload: AnalyzeRequest) -> AnalysisResult:
    try:
        return analyze_opportunity(payload.text, payload.language)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
