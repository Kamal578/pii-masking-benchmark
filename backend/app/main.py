from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import AnalyzeRequest, AnalyzeResponse, ExampleOut, HealthResponse, MetricsResponse, ShowcaseOut
from .services import analyze_text, gemini_is_configured, load_examples, load_metrics, load_showcases

app = FastAPI(title="PII Masking Benchmark Demo API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    metrics = load_metrics()
    return HealthResponse(
        ok=True,
        gemini_configured=gemini_is_configured(),
        pilot_metrics_available=bool(metrics["overall"]),
    )


@app.get("/api/metrics", response_model=MetricsResponse)
def metrics() -> MetricsResponse:
    return MetricsResponse(**load_metrics())


@app.get("/api/examples", response_model=list[ExampleOut])
def examples(limit: int = 8) -> list[ExampleOut]:
    return [ExampleOut(**row) for row in load_examples(limit=limit)]


@app.get("/api/showcases", response_model=list[ShowcaseOut])
def showcases() -> list[ShowcaseOut]:
    return [ShowcaseOut(**row) for row in load_showcases()]


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    return AnalyzeResponse(**analyze_text(request.text, request.run_gemini, request.model))
