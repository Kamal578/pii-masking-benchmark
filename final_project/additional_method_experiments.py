#!/usr/bin/env python3
"""Run additional final-project comparisons on an existing benchmark sample.

The original pipeline compares default Presidio with Gemini Flash. This script
adds two stronger/more varied comparisons without changing the original run:

1. Presidio with custom field-aware recognizers.
2. A local Ollama model prompted for structured PII extraction.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "interim_project"))

from interim_pipeline import (  # noqa: E402
    CATEGORIES,
    Entity,
    add_prf,
    category_scores,
    dedupe_entities,
    gemini_entities_from_json,
    gemini_prompt,
    load_existing_sample,
    mask_text,
    run_presidio,
    score_predictions,
)


DEFAULT_SAMPLE = Path("final_project/experiments/sample200_t0/pilot_sample.jsonl")
DEFAULT_OUTPUT = Path("final_project/experiments/additional_methods")
DEFAULT_OLLAMA_MODEL = "llama3.1:latest"


VALUE = r"(?P<value>[^\n\r]{2,90}?)"
QUOTED_VALUE = r"[\"']?(?P<value>[^\"'\n\r]{2,90}?)[\"']?(?=\s*(?:[,;}\\]]|$))"
FIELD_SEP = r"[\"']?\s*[:=]\s*"
FIELD_PATTERNS: dict[str, list[tuple[str, str, float]]] = {
    "PERSON": [
        ("name_field", rf"\b(?:full\s*name|first\s*name|last\s*name|middle\s*name|name)\b{FIELD_SEP}{QUOTED_VALUE}", 0.72),
    ],
    "EMAIL_ADDRESS": [
        ("email_regex", r"\b(?P<value>[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,})\b", 0.90),
    ],
    "PHONE_NUMBER": [
        ("phone_field", rf"\b(?:phone\s*number|phone|mobile|telephone|tel|contact\s*number)\b{FIELD_SEP}{QUOTED_VALUE}", 0.74),
    ],
    "LOCATION": [
        ("location_field", rf"\b(?:city|state|country|county|province)\b{FIELD_SEP}{QUOTED_VALUE}", 0.70),
    ],
    "DATE_TIME": [
        ("date_field", rf"\b(?:evaluation\s*time|scheduled\s*time|appointment\s*time|appointment|start\s*date|birth\s*date|date|time|dob)\b{FIELD_SEP}{QUOTED_VALUE}", 0.70),
    ],
    "STREET_ADDRESS": [
        ("address_field", rf"\b(?:address|street|building|postcode|postal\s*code|zip|zipcode)\b{FIELD_SEP}{QUOTED_VALUE}", 0.74),
    ],
    "US_DRIVER_LICENSE": [
        ("id_field", rf"\b(?:student\s*id|user\s*id|component\s*id|username|user|password|pass|passport\s*number|passport|driver'?s\s*license|driving\s*license\s*number|driver\s*license|license|ssn|social\s*number|social\s*security\s*number|account\s*number|credit\s*card\s*number|credit\s*card|id)\b{FIELD_SEP}{QUOTED_VALUE}", 0.76),
    ],
}

FIELD_TO_SHARED = {
    "PERSON": "NAME",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "PHONE",
    "LOCATION": "LOCATION",
    "DATE_TIME": "DATE",
    "US_DRIVER_LICENSE": "ID",
    "STREET_ADDRESS": "ADDRESS",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run final-project additional method experiments.")
    parser.add_argument("--sample", type=Path, default=DEFAULT_SAMPLE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=50, help="Number of examples to run for local Ollama.")
    parser.add_argument("--skip-ollama", action="store_true")
    parser.add_argument("--skip-presidio-custom", action="store_true")
    parser.add_argument("--ollama-model", default=DEFAULT_OLLAMA_MODEL)
    parser.add_argument("--ollama-temperature", type=float, default=0.0)
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--ollama-timeout", type=int, default=90)
    return parser.parse_args()


def custom_field_entities(text: str) -> list[Entity]:
    entities = []
    for native_label, patterns in FIELD_PATTERNS.items():
        mapped = FIELD_TO_SHARED[native_label]
        for _pattern_name, pattern, _score in patterns:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE | re.MULTILINE):
                start, end = match.span("value")
                if end <= start:
                    continue
                value = text[start:end].strip(" \t\r\n\"'`.,;")
                adjusted_start = text.find(value, start, end)
                if adjusted_start < 0 or not value:
                    continue
                adjusted_end = adjusted_start + len(value)
                entities.append(Entity(start=adjusted_start, end=adjusted_end, label=mapped, text=value))
    return sorted(dedupe_entities(entities), key=lambda e: (e.start, e.end, e.label))


def overlaps(left: Entity, right: Entity) -> bool:
    return not (left.end <= right.start or left.start >= right.end)


def run_presidio_augmented(text: str) -> tuple[list[Entity], float, str]:
    start_time = time.perf_counter()
    base_entities, base_elapsed, spacy_model = run_presidio(text)
    field_entities = custom_field_entities(text)
    merged = list(base_entities)
    for entity in field_entities:
        if not any(entity.key() == existing.key() for existing in merged):
            merged.append(entity)
    elapsed = time.perf_counter() - start_time
    return sorted(dedupe_entities(merged), key=lambda e: (e.start, e.end, e.label)), max(elapsed, base_elapsed), spacy_model


def model_slug(model: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", model).strip("_").lower()
    return clean or "model"


def ollama_payload(text: str, model: str, temperature: float) -> dict[str, Any]:
    prompt = (
        gemini_prompt(text)
        + "\nReturn a JSON object with exactly one key, entities, whose value is the array. "
        + "Do not include markdown."
    )
    return {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": temperature,
            "num_ctx": 8192,
        },
    }


def run_ollama(text: str, model: str, url: str, timeout: int, temperature: float) -> tuple[list[Entity], dict[str, Any], float]:
    payload = json.dumps(ollama_payload(text, model, temperature)).encode("utf-8")
    request = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    start_time = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
        elapsed = time.perf_counter() - start_time
        outer = json.loads(body)
        response_text = outer.get("response", "")
        parsed_outer = parse_local_json(response_text)
        rows = parsed_outer.get("entities", parsed_outer if isinstance(parsed_outer, list) else [])
        if not isinstance(rows, list):
            raise ValueError("Ollama JSON did not contain an entity array.")
        entities = gemini_entities_from_json(text, rows)
        raw = {
            "raw_text": response_text,
            "error": None,
            "model": model,
            "temperature": temperature,
            "usage_metadata": {
                "prompt_eval_count": outer.get("prompt_eval_count"),
                "eval_count": outer.get("eval_count"),
                "total_duration": outer.get("total_duration"),
                "load_duration": outer.get("load_duration"),
                "prompt_eval_duration": outer.get("prompt_eval_duration"),
                "eval_duration": outer.get("eval_duration"),
            },
        }
        return entities, raw, elapsed
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        elapsed = time.perf_counter() - start_time
        return [], {"raw_text": "", "error": f"{type(exc).__name__}: {exc}", "model": model, "temperature": temperature}, elapsed


def parse_local_json(raw_text: str) -> Any:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    return json.loads(text)


def aggregate(method_rows: dict[str, list[list[Entity]]], gold_rows: list[list[Entity]]) -> list[dict[str, Any]]:
    rows = []
    for method, predictions in method_rows.items():
        totals = {"tp": 0, "fp": 0, "fn": 0}
        for gold, pred in zip(gold_rows, predictions):
            score = score_predictions(gold, pred)
            for key in totals:
                totals[key] += int(score[key])
        rows.append({"method": method, **add_prf(totals)})
    return rows


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_method_metrics(output_dir: Path, method_rows: dict[str, list[list[Entity]]], gold_rows: list[list[Entity]]) -> None:
    with (output_dir / "additional_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "tp", "fp", "fn", "precision", "recall", "f1"])
        writer.writeheader()
        for row in aggregate(method_rows, gold_rows):
            writer.writerow(row)

    with (output_dir / "additional_metrics_by_category.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "category", "tp", "fp", "fn", "precision", "recall", "f1"])
        writer.writeheader()
        for method, preds in method_rows.items():
            for category, score in category_scores(gold_rows, preds).items():
                writer.writerow({"method": method, "category": category, **score})


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    rows = load_existing_sample(args.sample)
    gold_rows = [[Entity(**entity) if isinstance(entity, dict) else entity for entity in row["_gold_entities"]] for row in rows]
    method_rows: dict[str, list[list[Entity]]] = {}
    metadata: dict[str, Any] = {
        "run_started_utc": datetime.now(timezone.utc).isoformat(),
        "source_sample": str(args.sample),
        "source_sample_size": len(rows),
        "ollama_limit": args.limit,
        "ollama_model": args.ollama_model,
        "ollama_temperature": args.ollama_temperature,
        "methods": [],
    }

    if not args.skip_presidio_custom:
        custom_rows = []
        predictions = []
        total_time = 0.0
        for index, row in enumerate(rows):
            text = row["source_text"]
            entities, elapsed, spacy_model = run_presidio_augmented(text)
            total_time += elapsed
            predictions.append(entities)
            custom_rows.append(
                {
                    "row_index": index,
                    "id": row.get("id"),
                    "entities": [asdict(e) for e in entities],
                    "masked_text": mask_text(text, entities),
                    "elapsed_seconds": elapsed,
                    "score": score_predictions(gold_rows[index], entities),
                }
            )
        write_jsonl(args.output_dir / "presidio_custom_predictions.jsonl", custom_rows)
        method_rows["Presidio + Field Rules"] = predictions
        presidio_full_dir = args.output_dir / "presidio_field_rules_full"
        presidio_full_dir.mkdir(parents=True, exist_ok=True)
        write_method_metrics(presidio_full_dir, {"Presidio + Field Rules": predictions}, gold_rows)
        metadata["methods"].append(
            {
                "method": "Presidio + Field Rules",
                "sample_size": len(rows),
                "total_seconds": total_time,
                "configuration": {
                    "base": f"Presidio AnalyzerEngine with {spacy_model}",
                    "augmentation": "non-overlapping field-value regex rules mapped to the shared taxonomy",
                    "field_rule_native_labels": sorted(FIELD_PATTERNS),
                },
            }
        )
        print(f"Presidio field-rule configuration completed: {len(rows)} examples, {total_time:.2f}s")

    if not args.skip_ollama:
        local_rows = rows[: args.limit]
        local_gold = gold_rows[: args.limit]
        local_predictions = []
        raw_rows = []
        total_time = 0.0
        invalid = 0
        slug = model_slug(args.ollama_model)
        for index, row in enumerate(local_rows):
            text = row["source_text"]
            entities, raw, elapsed = run_ollama(
                text,
                args.ollama_model,
                args.ollama_url,
                args.ollama_timeout,
                args.ollama_temperature,
            )
            total_time += elapsed
            if raw.get("error"):
                invalid += 1
            local_predictions.append(entities)
            raw_rows.append(
                {
                    "row_index": index,
                    "id": row.get("id"),
                    "entities": [asdict(e) for e in entities],
                    "masked_text": mask_text(text, entities),
                    "elapsed_seconds": elapsed,
                    "score": score_predictions(local_gold[index], entities),
                    "raw": raw,
                }
            )
            print(f"Ollama {index + 1}/{len(local_rows)}: entities={len(entities)} elapsed={elapsed:.2f}s error={bool(raw.get('error'))}")
        write_jsonl(args.output_dir / f"ollama_{slug}_predictions.jsonl", raw_rows)
        method_rows[f"Ollama {args.ollama_model}"] = local_predictions
        metadata["methods"].append(
            {
                "method": f"Ollama {args.ollama_model}",
                "sample_size": len(local_rows),
                "total_seconds": total_time,
                "invalid_outputs": invalid,
                "configuration": {
                    "api": args.ollama_url,
                    "temperature": args.ollama_temperature,
                    "format": "json",
                },
            }
        )
        subset_dir = args.output_dir / f"ollama_{slug}_subset"
        subset_dir.mkdir(parents=True, exist_ok=True)
        write_method_metrics(subset_dir, {f"Ollama {args.ollama_model}": local_predictions}, local_gold)

    if method_rows:
        # Metrics for methods with different sample sizes are also written
        # separately above for Ollama. This file uses the aligned prefix length.
        min_len = min(len(preds) for preds in method_rows.values())
        aligned_gold = gold_rows[:min_len]
        aligned_methods = {method: preds[:min_len] for method, preds in method_rows.items()}
        write_method_metrics(args.output_dir, aligned_methods, aligned_gold)

    (args.output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote additional method outputs to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
