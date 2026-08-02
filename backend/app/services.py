from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

CURRENT_FILE = Path(__file__).resolve()
ROOT_CANDIDATES = [
    CURRENT_FILE.parents[2],  # deliverable/backend/app/services.py -> deliverable
    CURRENT_FILE.parents[3],  # original demo_fullstack/backend/app/services.py -> repository root
    Path("/app"),             # Docker image root
]
ROOT = next((candidate for candidate in ROOT_CANDIDATES if (candidate / "interim_project").exists()), ROOT_CANDIDATES[0])
INTERIM_DIR = ROOT / "interim_project"
FINAL_OUTPUTS = ROOT / "final_project" / "experiments" / "sample200_t0"
SAMPLE100_OUTPUTS = ROOT / "final_project" / "experiments" / "sample100_t0"
INTERIM_OUTPUTS = INTERIM_DIR / "interim_outputs"


def _select_outputs_dir() -> Path:
    for candidate in (FINAL_OUTPUTS, SAMPLE100_OUTPUTS, INTERIM_OUTPUTS):
        if (candidate / "pilot_metrics.csv").exists() and (candidate / "pilot_sample.jsonl").exists():
            return candidate
    return FINAL_OUTPUTS


PILOT_OUTPUTS = _select_outputs_dir()
sys.path.insert(0, str(INTERIM_DIR))

cache_dir = os.environ.get("TLDEXTRACT_CACHE")
if not cache_dir:
    cache_root = ROOT / ".cache" / "tldextract"
    cache_root.mkdir(parents=True, exist_ok=True)
    os.environ["TLDEXTRACT_CACHE"] = str(cache_root)

from interim_pipeline import DEFAULT_MODEL, Entity, mask_text, run_gemini, run_presidio  # noqa: E402

load_dotenv(INTERIM_DIR / ".env")
load_dotenv(ROOT / ".env")

def entity_to_dict(entity: Entity) -> dict[str, Any]:
    return {
        "start": entity.start,
        "end": entity.end,
        "label": entity.label,
        "text": entity.text,
    }


def gemini_is_configured() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))


def estimate_gemini_cost(raw: dict[str, Any]) -> tuple[int, float] | None:
    usage = raw.get("usage_metadata") or {}
    prompt_tokens = int(usage.get("prompt_token_count") or usage.get("promptTokenCount") or 0)
    output_tokens = int(usage.get("candidates_token_count") or usage.get("candidatesTokenCount") or 0)
    thinking_tokens = int(usage.get("thoughts_token_count") or usage.get("thoughtsTokenCount") or 0)
    total_tokens = int(
        usage.get("total_token_count") or usage.get("totalTokenCount") or prompt_tokens + output_tokens + thinking_tokens
    )
    if not total_tokens:
        return None
    estimated_cost = (prompt_tokens / 1_000_000 * 0.30) + ((output_tokens + thinking_tokens) / 1_000_000 * 2.50)
    return total_tokens, estimated_cost


def analyze_text(text: str, run_gemini_api: bool, model: str | None = None) -> dict[str, Any]:
    presidio_entities, presidio_elapsed, spacy_model = run_presidio(text)
    presidio_result = {
        "method": "Presidio",
        "entities": [entity_to_dict(entity) for entity in presidio_entities],
        "masked_text": mask_text(text, presidio_entities),
        "elapsed_seconds": presidio_elapsed,
        "spacy_model": spacy_model,
        "model": None,
        "api_error": None,
        "token_count": None,
        "estimated_cost_usd": None,
    }

    gemini_result = None
    if run_gemini_api:
        if not gemini_is_configured():
            gemini_result = {
                "method": "Gemini Flash",
                "entities": [],
                "masked_text": text,
                "elapsed_seconds": 0.0,
                "model": model or DEFAULT_MODEL,
                "spacy_model": None,
                "api_error": "GEMINI_API_KEY is not configured.",
                "token_count": None,
                "estimated_cost_usd": None,
            }
        else:
            selected_model = model or DEFAULT_MODEL
            gemini_entities, raw, gemini_elapsed = run_gemini(
                text,
                selected_model,
                max_retries=1,
                api_timeout_ms=30000,
                temperature=0.0,
                thinking_budget=0,
                transport="curl",
                relaxed_safety_settings=True,
            )
            cost = estimate_gemini_cost(raw)
            gemini_result = {
                "method": "Gemini Flash",
                "entities": [entity_to_dict(entity) for entity in gemini_entities],
                "masked_text": mask_text(text, gemini_entities),
                "elapsed_seconds": gemini_elapsed,
                "model": selected_model,
                "spacy_model": None,
                "api_error": raw.get("error"),
                "token_count": cost[0] if cost else None,
                "estimated_cost_usd": cost[1] if cost else None,
            }

    return {
        "input_text": text,
        "presidio": presidio_result,
        "gemini": gemini_result,
    }


def load_metrics() -> dict[str, list[dict[str, Any]]]:
    return {
        "overall": _load_metric_csv(PILOT_OUTPUTS / "pilot_metrics.csv", has_category=False),
        "by_category": _load_metric_csv(PILOT_OUTPUTS / "pilot_metrics_by_category.csv", has_category=True),
    }


def _load_metric_csv(path: Path, has_category: bool) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "method": row["method"],
                    "category": row["category"] if has_category else None,
                    "tp": int(row["tp"]),
                    "fp": int(row["fp"]),
                    "fn": int(row["fn"]),
                    "precision": float(row["precision"]),
                    "recall": float(row["recall"]),
                    "f1": float(row["f1"]),
                }
            )
    return rows


def load_examples(limit: int = 8) -> list[dict[str, Any]]:
    path = PILOT_OUTPUTS / "pilot_sample.jsonl"
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            rows.append(
                {
                    "id": str(item.get("id", item.get("row_index"))),
                    "row_index": int(item.get("row_index", len(rows))),
                    "source_text": item["source_text"],
                    "gold_entities": item.get("gold_entities", []),
                }
            )
            if len(rows) >= limit:
                break
    return rows


def load_showcases() -> list[dict[str, Any]]:
    sample_rows = {int(row["row_index"]): row for row in _load_jsonl(PILOT_OUTPUTS / "pilot_sample.jsonl")}
    presidio_rows = {int(row["row_index"]): row for row in _load_jsonl(PILOT_OUTPUTS / "presidio_predictions.jsonl")}
    gemini_rows = {int(row["row_index"]): row for row in _load_jsonl(PILOT_OUTPUTS / "gemini_predictions.jsonl")}

    showcases: list[dict[str, Any]] = []
    for row_index, metadata in _select_showcase_cases(sample_rows, presidio_rows, gemini_rows).items():
        sample = sample_rows.get(row_index)
        presidio = presidio_rows.get(row_index)
        gemini = gemini_rows.get(row_index)
        if not sample or not presidio or not gemini:
            continue
        showcases.append(
            {
                "id": str(sample.get("id", row_index)),
                "row_index": row_index,
                "title": metadata["title"],
                "summary": metadata["summary"],
                "source_text": sample["source_text"],
                "gold_entities": sample.get("gold_entities", []),
                "presidio_entities": presidio.get("entities", []),
                "gemini_entities": gemini.get("entities", []),
                "presidio_masked_text": presidio.get("masked_text", sample["source_text"]),
                "gemini_masked_text": gemini.get("masked_text", sample["source_text"]),
                "presidio_score": presidio.get("score", _empty_score()),
                "gemini_score": gemini.get("score", _empty_score()),
            }
        )
    return showcases


def _select_showcase_cases(
    sample_rows: dict[int, dict[str, Any]],
    presidio_rows: dict[int, dict[str, Any]],
    gemini_rows: dict[int, dict[str, Any]],
) -> dict[int, dict[str, str]]:
    scored_cases: list[tuple[float, int, int, float, float]] = []
    for row_index, sample in sample_rows.items():
        presidio = presidio_rows.get(row_index)
        gemini = gemini_rows.get(row_index)
        if not presidio or not gemini:
            continue
        gold_count = len(sample.get("gold_entities", []))
        presidio_f1 = float(presidio.get("score", {}).get("f1", 0.0))
        gemini_f1 = float(gemini.get("score", {}).get("f1", 0.0))
        scored_cases.append((gemini_f1 - presidio_f1, row_index, gold_count, presidio_f1, gemini_f1))

    selected: list[tuple[float, int, int, float, float]] = []
    selected.extend(sorted((c for c in scored_cases if c[2] >= 2 and c[4] >= 0.65), reverse=True)[:4])
    selected.extend(sorted((c for c in scored_cases if c[0] < 0 and c[2] >= 1))[:2])

    if len(selected) < 6:
        existing = {case[1] for case in selected}
        for case in sorted(scored_cases, reverse=True):
            if case[1] not in existing:
                selected.append(case)
                existing.add(case[1])
            if len(selected) >= 6:
                break

    cases: dict[int, dict[str, str]] = {}
    for delta, row_index, gold_count, presidio_f1, gemini_f1 in selected[:6]:
        if delta >= 0:
            title = f"Gemini advantage: row {row_index}"
            summary = (
                f"Gemini reached F1 {gemini_f1:.2f} versus Presidio {presidio_f1:.2f} "
                f"on a benchmark text with {gold_count} gold entities."
            )
        else:
            title = f"Presidio advantage: row {row_index}"
            summary = (
                f"Presidio reached F1 {presidio_f1:.2f} versus Gemini {gemini_f1:.2f} "
                f"on a benchmark text with {gold_count} gold entities."
            )
        cases[row_index] = {"title": title, "summary": summary}
    return cases


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _empty_score() -> dict[str, Any]:
    return {"tp": 0, "fp": 0, "fn": 0, "precision": 0.0, "recall": 0.0, "f1": 0.0}
