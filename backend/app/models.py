from __future__ import annotations

from pydantic import BaseModel, Field


class EntityOut(BaseModel):
    start: int
    end: int
    label: str
    text: str


class MethodResult(BaseModel):
    method: str
    entities: list[EntityOut]
    masked_text: str
    elapsed_seconds: float
    model: str | None = None
    spacy_model: str | None = None
    api_error: str | None = None
    token_count: int | None = None
    estimated_cost_usd: float | None = None


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    run_gemini: bool = True
    model: str | None = None


class AnalyzeResponse(BaseModel):
    input_text: str
    presidio: MethodResult
    gemini: MethodResult | None


class HealthResponse(BaseModel):
    ok: bool
    gemini_configured: bool
    pilot_metrics_available: bool


class MetricRow(BaseModel):
    method: str
    precision: float
    recall: float
    f1: float
    tp: int | None = None
    fp: int | None = None
    fn: int | None = None
    category: str | None = None


class MetricsResponse(BaseModel):
    overall: list[MetricRow]
    by_category: list[MetricRow]


class ExampleOut(BaseModel):
    id: str
    row_index: int
    source_text: str
    gold_entities: list[EntityOut]


class ScoreOut(BaseModel):
    tp: int
    fp: int
    fn: int
    precision: float
    recall: float
    f1: float


class ShowcaseOut(BaseModel):
    id: str
    row_index: int
    title: str
    summary: str
    source_text: str
    gold_entities: list[EntityOut]
    presidio_entities: list[EntityOut]
    gemini_entities: list[EntityOut]
    presidio_masked_text: str
    gemini_masked_text: str
    presidio_score: ScoreOut
    gemini_score: ScoreOut
