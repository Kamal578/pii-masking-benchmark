#!/usr/bin/env python3
"""Run the 50-example interim PII masking pilot."""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from dotenv import load_dotenv

DATASET_NAME = "ai4privacy/pii-masking-300k"
DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_SEED = 6917
DEFAULT_SAMPLE_SIZE = 50
OUTPUT_DIR = Path("interim_project/interim_outputs")

CATEGORIES = [
    "NAME",
    "EMAIL",
    "PHONE",
    "ADDRESS",
    "LOCATION",
    "DATE",
    "ID",
    "ORGANIZATION",
]

LABEL_MAP = {
    "FIRSTNAME": "NAME",
    "FIRSTNAME1": "NAME",
    "FIRSTNAME2": "NAME",
    "LASTNAME": "NAME",
    "LASTNAME1": "NAME",
    "LASTNAME2": "NAME",
    "MIDDLENAME": "NAME",
    "NAME": "NAME",
    "FULLNAME": "NAME",
    "EMAIL": "EMAIL",
    "EMAILADDRESS": "EMAIL",
    "TEL": "PHONE",
    "PHONE": "PHONE",
    "PHONENUMBER": "PHONE",
    "TELEPHONE": "PHONE",
    "MOBILE": "PHONE",
    "ADDRESS": "ADDRESS",
    "STREET": "ADDRESS",
    "BUILDING": "ADDRESS",
    "POSTCODE": "ADDRESS",
    "ZIPCODE": "ADDRESS",
    "ZIP": "ADDRESS",
    "CITY": "LOCATION",
    "STATE": "LOCATION",
    "COUNTRY": "LOCATION",
    "LOCATION": "LOCATION",
    "DATE": "DATE",
    "TIME": "DATE",
    "ID": "ID",
    "IDCARD": "ID",
    "PASSPORT": "ID",
    "DRIVERLICENSE": "ID",
    "SOCIALNUMBER": "ID",
    "SSN": "ID",
    "ACCOUNTNUMBER": "ID",
    "CREDITCARDNUMBER": "ID",
    "CREDITCARD": "ID",
    "USERNAME": "ID",
    "USER": "ID",
    "PASS": "ID",
    "PASSWORD": "ID",
    "ORGANIZATION": "ORGANIZATION",
    "ORG": "ORGANIZATION",
    "COMPANY": "ORGANIZATION",
    "UNIVERSITY": "ORGANIZATION",
    "SCHOOL": "ORGANIZATION",
}

PRESIDIO_MAP = {
    "PERSON": "NAME",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "PHONE",
    "LOCATION": "LOCATION",
    "DATE_TIME": "DATE",
    "US_SSN": "ID",
    "US_DRIVER_LICENSE": "ID",
    "US_PASSPORT": "ID",
    "CREDIT_CARD": "ID",
    "IBAN_CODE": "ID",
    "IP_ADDRESS": "ID",
    "NRP": "ID",
    "ORGANIZATION": "ORGANIZATION",
    "ORG": "ORGANIZATION",
}


@dataclass(frozen=True)
class Entity:
    start: int
    end: int
    label: str
    text: str

    def key(self) -> tuple[int, int, str]:
        return (self.start, self.end, self.label)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the interim PII masking pilot.")
    parser.add_argument("--sample-size", type=int, default=DEFAULT_SAMPLE_SIZE)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--skip-gemini", action="store_true", help="Run data and Presidio only.")
    parser.add_argument("--reuse-sample", action="store_true", help="Reuse output-dir/pilot_sample.jsonl instead of loading Hugging Face.")
    parser.add_argument("--max-retries", type=int, default=2, help="Application-level retries after SDK retry handling.")
    parser.add_argument("--sdk-retry-attempts", type=int, default=5, help="HTTP attempts handled by the Google Gen AI SDK.")
    parser.add_argument("--api-timeout-ms", type=int, default=60000)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument(
        "--thinking-budget",
        type=int,
        default=0,
        help="Thinking token budget for 2.5 models. Use 0 to disable, -1 for automatic.",
    )
    parser.add_argument("--max-output-tokens", type=int, default=2048)
    parser.add_argument("--sleep-between-calls", type=float, default=0.5)
    parser.add_argument("--gemini-transport", choices=["curl", "sdk"], default="curl")
    parser.add_argument(
        "--relaxed-safety-settings",
        action="store_true",
        help="Set configurable Gemini harm-category thresholds to BLOCK_NONE for synthetic benchmark text.",
    )
    return parser.parse_args()


def normalize_label(label: str | None) -> str | None:
    if not label:
        return None
    clean = re.sub(r"[^A-Za-z0-9]", "", label).upper()
    return LABEL_MAP.get(clean)


def normalize_presidio_label(label: str | None) -> str | None:
    if not label:
        return None
    return PRESIDIO_MAP.get(label.upper())


def load_dataset_rows(sample_size: int, seed: int) -> list[dict[str, Any]]:
    from datasets import load_dataset

    ds = load_dataset(DATASET_NAME, split="train", streaming=True)
    candidates: list[dict[str, Any]] = []
    target_pool = max(sample_size * 30, 500)
    for row in ds:
        if row.get("language") == "English" and row.get("privacy_mask"):
            candidates.append(row)
        if len(candidates) >= target_pool:
            break
    if len(candidates) < sample_size:
        raise RuntimeError(f"Only found {len(candidates)} usable English examples.")
    rng = random.Random(seed)
    rng.shuffle(candidates)
    return candidates[:sample_size]


def load_existing_sample(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            rows.append(
                {
                    "id": item.get("id"),
                    "language": item.get("language", "English"),
                    "source_text": item["source_text"],
                    "_gold_entities": [Entity(**entity) for entity in item.get("gold_entities", [])],
                }
            )
    return rows


def ground_truth_entities(row: dict[str, Any]) -> list[Entity]:
    if "_gold_entities" in row:
        return sorted(dedupe_entities(row["_gold_entities"]), key=lambda e: (e.start, e.end, e.label))
    text = row["source_text"]
    entities: list[Entity] = []
    for item in row.get("privacy_mask") or []:
        mapped = normalize_label(item.get("label"))
        if not mapped:
            continue
        start = int(item["start"])
        end = int(item["end"])
        if start < 0 or end <= start or end > len(text):
            continue
        entities.append(Entity(start=start, end=end, label=mapped, text=text[start:end]))
    return sorted(dedupe_entities(entities), key=lambda e: (e.start, e.end, e.label))


def dedupe_entities(entities: Iterable[Entity]) -> list[Entity]:
    seen: dict[tuple[int, int, str], Entity] = {}
    for entity in entities:
        seen[entity.key()] = entity
    return list(seen.values())


def mask_text(text: str, entities: Iterable[Entity]) -> str:
    result = text
    clean_entities = sorted(dedupe_entities(entities), key=lambda e: (e.start, e.end), reverse=True)
    occupied: list[tuple[int, int]] = []
    for entity in clean_entities:
        if any(not (entity.end <= s or entity.start >= e) for s, e in occupied):
            continue
        result = result[: entity.start] + f"[{entity.label}]" + result[entity.end :]
        occupied.append((entity.start, entity.end))
    return result


def run_presidio(text: str) -> tuple[list[Entity], float, str]:
    start_time = time.perf_counter()
    from presidio_analyzer import AnalyzerEngine

    analyzer = get_presidio_analyzer()
    results = analyzer.analyze(text=text, language="en")
    elapsed = time.perf_counter() - start_time
    entities: list[Entity] = []
    for result in results:
        mapped = normalize_presidio_label(result.entity_type)
        if not mapped:
            continue
        entities.append(Entity(start=result.start, end=result.end, label=mapped, text=text[result.start : result.end]))
    return sorted(dedupe_entities(entities), key=lambda e: (e.start, e.end, e.label)), elapsed, get_spacy_model_name()


_PRESIDIO_ANALYZER = None
_SPACY_MODEL = None


def get_spacy_model_name() -> str:
    global _SPACY_MODEL
    if _SPACY_MODEL:
        return _SPACY_MODEL
    try:
        import spacy

        for model in ("en_core_web_lg", "en_core_web_sm"):
            try:
                spacy.load(model)
                _SPACY_MODEL = model
                return model
            except OSError:
                continue
    except Exception:
        pass
    _SPACY_MODEL = "unknown"
    return _SPACY_MODEL


def get_presidio_analyzer():
    global _PRESIDIO_ANALYZER
    if _PRESIDIO_ANALYZER is not None:
        return _PRESIDIO_ANALYZER
    from presidio_analyzer import AnalyzerEngine
    from presidio_analyzer.nlp_engine import NlpEngineProvider

    model_name = get_spacy_model_name()
    if model_name == "unknown":
        raise RuntimeError("No spaCy English model found. Install en_core_web_sm or en_core_web_lg.")
    provider = NlpEngineProvider(
        nlp_configuration={
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "en", "model_name": model_name}],
        }
    )
    _PRESIDIO_ANALYZER = AnalyzerEngine(nlp_engine=provider.create_engine(), supported_languages=["en"])
    return _PRESIDIO_ANALYZER


def gemini_prompt(text: str) -> str:
    labels = ", ".join(CATEGORIES)
    return f"""Identify sensitive personal information in the text.

Allowed labels: {labels}

Return only a JSON array. Each item must have:
- text: exact substring from the source
- label: one allowed label
- start: zero-based start character offset
- end: zero-based exclusive end character offset

Rules:
- Use exact source substrings.
- Do not infer entities not present in the text.
- If no entities are present, return [].
- Prefer these mappings: person names=NAME, email=EMAIL, phone=PHONE, street/postcode/building=ADDRESS, city/state/country=LOCATION, date/time=DATE, passport/license/account/username/password/SSN=ID, company/school/university=ORGANIZATION.

Text:
{text}
"""


GEMINI_RESPONSE_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "text": {"type": "string"},
            "label": {"type": "string", "enum": CATEGORIES},
            "start": {"type": "integer"},
            "end": {"type": "integer"},
        },
        "required": ["text", "label", "start", "end"],
        "propertyOrdering": ["text", "label", "start", "end"],
    },
}


def run_gemini(
    text: str,
    model: str,
    max_retries: int,
    api_timeout_ms: int,
    temperature: float = 0.0,
    thinking_budget: int | None = 0,
    sdk_retry_attempts: int = 5,
    max_output_tokens: int = 2048,
    transport: str = "curl",
    relaxed_safety_settings: bool = False,
) -> tuple[list[Entity], dict[str, Any], float]:
    if transport == "curl":
        return run_gemini_curl(
            text=text,
            model=model,
            max_retries=max_retries,
            api_timeout_ms=api_timeout_ms,
            temperature=temperature,
            thinking_budget=thinking_budget,
            max_output_tokens=max_output_tokens,
            relaxed_safety_settings=relaxed_safety_settings,
        )
    return run_gemini_sdk(
        text=text,
        model=model,
        max_retries=max_retries,
        api_timeout_ms=api_timeout_ms,
        temperature=temperature,
        thinking_budget=thinking_budget,
        sdk_retry_attempts=sdk_retry_attempts,
        max_output_tokens=max_output_tokens,
        relaxed_safety_settings=relaxed_safety_settings,
    )


def run_gemini_sdk(
    text: str,
    model: str,
    max_retries: int,
    api_timeout_ms: int,
    temperature: float = 0.0,
    thinking_budget: int | None = 0,
    sdk_retry_attempts: int = 5,
    max_output_tokens: int = 2048,
    relaxed_safety_settings: bool = False,
) -> tuple[list[Entity], dict[str, Any], float]:
    from google import genai
    from google.genai import types

    client = genai.Client(
        http_options=types.HttpOptions(
            timeout=api_timeout_ms,
            retry_options=types.HttpRetryOptions(
                attempts=sdk_retry_attempts,
                initial_delay=1.0,
                max_delay=20.0,
                exp_base=2.0,
                jitter=1.0,
                http_status_codes=[408, 429, 500, 502, 503, 504],
            ),
        )
    )
    prompt = gemini_prompt(text)
    last_error = None
    start_time = time.perf_counter()
    for attempt in range(max_retries + 1):
        try:
            thinking_config = None
            if thinking_budget is not None:
                thinking_config = types.ThinkingConfig(thinking_budget=thinking_budget)
            safety_settings = None
            if relaxed_safety_settings:
                safety_settings = [
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
                ]
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_json_schema=GEMINI_RESPONSE_SCHEMA,
                    temperature=temperature,
                    thinking_config=thinking_config,
                    max_output_tokens=max_output_tokens,
                    safety_settings=safety_settings,
                ),
            )
            elapsed = time.perf_counter() - start_time
            raw_text = getattr(response, "text", "") or ""
            parsed = parse_gemini_json(raw_text)
            entities = gemini_entities_from_json(text, parsed)
            usage = getattr(response, "usage_metadata", None)
            raw = {
                "raw_text": raw_text,
                "attempts": attempt + 1,
                "sdk_retry_attempts": sdk_retry_attempts,
                "temperature": temperature,
                "thinking_budget": thinking_budget,
                "transport": "sdk",
                "relaxed_safety_settings": relaxed_safety_settings,
                "usage_metadata": usage.to_json_dict() if hasattr(usage, "to_json_dict") else None,
                "error": None,
            }
            return entities, raw, elapsed
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
            if attempt >= max_retries:
                break
            time.sleep(min(2**attempt, 8) + random.random())
    elapsed = time.perf_counter() - start_time
    return [], {
        "raw_text": "",
        "attempts": max_retries + 1,
        "sdk_retry_attempts": sdk_retry_attempts,
        "temperature": temperature,
        "thinking_budget": thinking_budget,
        "transport": "sdk",
        "relaxed_safety_settings": relaxed_safety_settings,
        "usage_metadata": None,
        "error": last_error,
    }, elapsed


def run_gemini_curl(
    text: str,
    model: str,
    max_retries: int,
    api_timeout_ms: int,
    temperature: float = 0.0,
    thinking_budget: int | None = 0,
    max_output_tokens: int = 2048,
    relaxed_safety_settings: bool = False,
) -> tuple[list[Entity], dict[str, Any], float]:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return [], {
            "raw_text": "",
            "attempts": 0,
            "temperature": temperature,
            "thinking_budget": thinking_budget,
            "transport": "curl",
            "relaxed_safety_settings": relaxed_safety_settings,
            "usage_metadata": None,
            "error": "Missing GEMINI_API_KEY or GOOGLE_API_KEY.",
        }, 0.0

    request_body = {
        "contents": [{"parts": [{"text": gemini_prompt(text)}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": GEMINI_RESPONSE_SCHEMA,
            "temperature": temperature,
            "thinkingConfig": {"thinkingBudget": thinking_budget} if thinking_budget is not None else None,
            "maxOutputTokens": max_output_tokens,
        },
    }
    if relaxed_safety_settings:
        request_body["safetySettings"] = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]
    request_body["generationConfig"] = {k: v for k, v in request_body["generationConfig"].items() if v is not None}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    timeout_seconds = max(1, int(api_timeout_ms / 1000))
    start_time = time.perf_counter()
    last_error = None

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False) as f:
        json.dump(request_body, f, ensure_ascii=False)
        request_path = f.name
    try:
        for attempt in range(max_retries + 1):
            config = "\n".join(
                [
                    "silent",
                    "show-error",
                    f"max-time = {timeout_seconds}",
                    'request = "POST"',
                    f'url = "{url}"',
                    f'header = "x-goog-api-key: {api_key}"',
                    'header = "Content-Type: application/json"',
                    f'data = "@{request_path}"',
                ]
            )
            completed = subprocess.run(
                ["curl", "--config", "-"],
                input=config,
                capture_output=True,
                text=True,
                timeout=timeout_seconds + 5,
                check=False,
            )
            if completed.returncode != 0:
                last_error = completed.stderr.strip() or f"curl exited with {completed.returncode}"
            else:
                try:
                    response = json.loads(completed.stdout)
                    if "error" in response:
                        last_error = json.dumps(response["error"], ensure_ascii=False)
                    else:
                        raw_text = extract_gemini_text(response)
                        parsed = parse_gemini_json(raw_text)
                        entities = gemini_entities_from_json(text, parsed)
                        elapsed = time.perf_counter() - start_time
                        return entities, {
                            "raw_text": raw_text,
                            "attempts": attempt + 1,
                            "temperature": temperature,
                            "thinking_budget": thinking_budget,
                            "transport": "curl",
                            "relaxed_safety_settings": relaxed_safety_settings,
                            "usage_metadata": response.get("usageMetadata"),
                            "model_version": response.get("modelVersion"),
                            "response_id": response.get("responseId"),
                            "error": None,
                        }, elapsed
                except Exception as exc:  # noqa: BLE001
                    last_error = f"{type(exc).__name__}: {exc}; body={completed.stdout[:1000]}"
            if attempt < max_retries:
                time.sleep(min(2**attempt, 8) + random.random())
    finally:
        Path(request_path).unlink(missing_ok=True)

    elapsed = time.perf_counter() - start_time
    return [], {
        "raw_text": "",
        "attempts": max_retries + 1,
        "temperature": temperature,
        "thinking_budget": thinking_budget,
        "transport": "curl",
        "relaxed_safety_settings": relaxed_safety_settings,
        "usage_metadata": None,
        "error": last_error,
    }, elapsed


def extract_gemini_text(response: dict[str, Any]) -> str:
    candidates = response.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini response had no candidates.")
    parts = candidates[0].get("content", {}).get("parts") or []
    texts = [part.get("text", "") for part in parts if part.get("text")]
    if not texts:
        raise ValueError("Gemini response had no text parts.")
    return "".join(texts)


def parse_gemini_json(raw_text: str) -> list[dict[str, Any]]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    parsed = json.loads(text)
    if not isinstance(parsed, list):
        raise ValueError("Gemini response was not a JSON array.")
    return parsed


def gemini_entities_from_json(source: str, rows: list[dict[str, Any]]) -> list[Entity]:
    entities: list[Entity] = []
    for row in rows:
        mapped = normalize_label(str(row.get("label", "")))
        if not mapped:
            continue
        text = str(row.get("text", ""))
        start = row.get("start")
        end = row.get("end")
        if isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= len(source):
            if source[start:end] != text:
                found = source.find(text)
                if found >= 0:
                    start, end = found, found + len(text)
                else:
                    continue
        elif text:
            found = source.find(text)
            if found < 0:
                continue
            start, end = found, found + len(text)
        else:
            continue
        entities.append(Entity(start=start, end=end, label=mapped, text=source[start:end]))
    return sorted(dedupe_entities(entities), key=lambda e: (e.start, e.end, e.label))


def score_predictions(gold: list[Entity], pred: list[Entity]) -> dict[str, int | float]:
    gold_keys = {e.key() for e in gold}
    pred_keys = {e.key() for e in pred}
    tp = len(gold_keys & pred_keys)
    fp = len(pred_keys - gold_keys)
    fn = len(gold_keys - pred_keys)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def category_scores(gold_rows: list[list[Entity]], pred_rows: list[list[Entity]]) -> dict[str, dict[str, int | float]]:
    result = {}
    for category in CATEGORIES:
        gold = [[e for e in row if e.label == category] for row in gold_rows]
        pred = [[e for e in row if e.label == category] for row in pred_rows]
        totals = {"tp": 0, "fp": 0, "fn": 0}
        for g, p in zip(gold, pred):
            score = score_predictions(g, p)
            for key in totals:
                totals[key] += int(score[key])
        result[category] = add_prf(totals)
    return result


def add_prf(totals: dict[str, int]) -> dict[str, int | float]:
    tp, fp, fn = totals["tp"], totals["fp"], totals["fn"]
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_env(output_dir: Path) -> None:
    load_dotenv(output_dir.parent / ".env")
    load_dotenv()


def main() -> int:
    args = parse_args()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    read_env(output_dir)

    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not gemini_key and not args.skip_gemini:
        print("Missing GEMINI_API_KEY. Add interim_project/.env or rerun with --skip-gemini.", file=sys.stderr)
        return 2

    if args.reuse_sample:
        sample_path = output_dir / "pilot_sample.jsonl"
        if not sample_path.exists():
            print(f"Cannot reuse sample; missing {sample_path}", file=sys.stderr)
            return 2
        rows = load_existing_sample(sample_path)
        if len(rows) < args.sample_size:
            print(f"Reusing {len(rows)} rows from {sample_path} instead of requested {args.sample_size}.")
        else:
            rows = rows[: args.sample_size]
    else:
        rows = load_dataset_rows(args.sample_size, args.seed)
    sample_rows = []
    gold_by_row: list[list[Entity]] = []
    presidio_by_row: list[list[Entity]] = []
    gemini_by_row: list[list[Entity]] = []
    presidio_prediction_rows = []
    gemini_prediction_rows = []
    raw_gemini_rows = []
    presidio_total_time = 0.0
    gemini_total_time = 0.0
    spacy_model = "unknown"

    for index, row in enumerate(rows):
        row_id = str(row.get("id", index))
        text = row["source_text"]
        gold = ground_truth_entities(row)
        gold_by_row.append(gold)
        presidio_entities, presidio_elapsed, spacy_model = run_presidio(text)
        presidio_total_time += presidio_elapsed
        presidio_by_row.append(presidio_entities)
        if args.skip_gemini:
            gemini_entities, gemini_raw, gemini_elapsed = [], {"skipped": True}, 0.0
        else:
            gemini_entities, gemini_raw, gemini_elapsed = run_gemini(
                text,
                args.model,
                args.max_retries,
                args.api_timeout_ms,
                args.temperature,
                args.thinking_budget,
                args.sdk_retry_attempts,
                args.max_output_tokens,
                args.gemini_transport,
                args.relaxed_safety_settings,
            )
            if args.sleep_between_calls > 0 and index < len(rows) - 1:
                time.sleep(args.sleep_between_calls)
        gemini_total_time += gemini_elapsed
        gemini_by_row.append(gemini_entities)

        sample_rows.append(
            {
                "row_index": index,
                "id": row_id,
                "language": row.get("language"),
                "source_text": text,
                "gold_entities": [asdict(e) for e in gold],
                "gold_masked": mask_text(text, gold),
            }
        )
        presidio_prediction_rows.append(
            {
                "row_index": index,
                "id": row_id,
                "entities": [asdict(e) for e in presidio_entities],
                "masked_text": mask_text(text, presidio_entities),
                "elapsed_seconds": presidio_elapsed,
                "score": score_predictions(gold, presidio_entities),
            }
        )
        gemini_prediction_rows.append(
            {
                "row_index": index,
                "id": row_id,
                "entities": [asdict(e) for e in gemini_entities],
                "masked_text": mask_text(text, gemini_entities),
                "elapsed_seconds": gemini_elapsed,
                "score": score_predictions(gold, gemini_entities),
                "raw": gemini_raw,
            }
        )
        raw_gemini_rows.append({"row_index": index, "id": row_id, "raw": gemini_raw})
        print(f"Processed {index + 1}/{len(rows)}: gold={len(gold)} presidio={len(presidio_entities)} gemini={len(gemini_entities)}")

    write_jsonl(output_dir / "pilot_sample.jsonl", sample_rows)
    write_jsonl(output_dir / "presidio_predictions.jsonl", presidio_prediction_rows)
    write_jsonl(output_dir / "gemini_predictions.jsonl", gemini_prediction_rows)
    write_jsonl(output_dir / "gemini_raw_responses.jsonl", raw_gemini_rows)

    write_metrics(output_dir, gold_by_row, presidio_by_row, gemini_by_row, args.skip_gemini)
    write_error_examples(output_dir, sample_rows, presidio_prediction_rows, gemini_prediction_rows)
    metadata = {
        "run_started_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": DATASET_NAME,
        "sample_size": args.sample_size,
        "seed": args.seed,
        "model": args.model,
        "gemini_skipped": args.skip_gemini,
        "spacy_model": spacy_model,
        "categories": CATEGORIES,
        "label_map": LABEL_MAP,
        "presidio_map": PRESIDIO_MAP,
        "presidio_total_seconds": presidio_total_time,
        "gemini_total_seconds": gemini_total_time,
        "api_timeout_ms": args.api_timeout_ms,
        "max_retries": args.max_retries,
        "sdk_retry_attempts": args.sdk_retry_attempts,
        "temperature": args.temperature,
        "thinking_budget": args.thinking_budget,
        "max_output_tokens": args.max_output_tokens,
        "sleep_between_calls": args.sleep_between_calls,
        "gemini_transport": args.gemini_transport,
        "relaxed_safety_settings": args.relaxed_safety_settings,
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote outputs to {output_dir}")
    return 0


def write_metrics(
    output_dir: Path,
    gold_by_row: list[list[Entity]],
    presidio_by_row: list[list[Entity]],
    gemini_by_row: list[list[Entity]],
    gemini_skipped: bool,
) -> None:
    methods = {"Presidio": presidio_by_row}
    if not gemini_skipped:
        methods["Gemini Flash"] = gemini_by_row
    with (output_dir / "pilot_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "tp", "fp", "fn", "precision", "recall", "f1"])
        writer.writeheader()
        for method, preds in methods.items():
            totals = {"tp": 0, "fp": 0, "fn": 0}
            for gold, pred in zip(gold_by_row, preds):
                score = score_predictions(gold, pred)
                for key in totals:
                    totals[key] += int(score[key])
            writer.writerow({"method": method, **add_prf(totals)})

    with (output_dir / "pilot_metrics_by_category.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "category", "tp", "fp", "fn", "precision", "recall", "f1"])
        writer.writeheader()
        for method, preds in methods.items():
            for category, score in category_scores(gold_by_row, preds).items():
                writer.writerow({"method": method, "category": category, **score})


def write_error_examples(
    output_dir: Path,
    samples: list[dict[str, Any]],
    presidio_rows: list[dict[str, Any]],
    gemini_rows: list[dict[str, Any]],
) -> None:
    lines = ["# Interim Pilot Error Examples", ""]
    count = 0
    for sample, presidio, gemini in zip(samples, presidio_rows, gemini_rows):
        for method, row in (("Presidio", presidio), ("Gemini Flash", gemini)):
            score = row["score"]
            if score["fp"] or score["fn"]:
                lines.extend(
                    [
                        f"## Example {sample['row_index']} - {method}",
                        "",
                        f"- Score: TP={score['tp']} FP={score['fp']} FN={score['fn']} F1={score['f1']:.3f}",
                        f"- Gold: {sample['gold_entities']}",
                        f"- Predicted: {row['entities']}",
                        "",
                        "```text",
                        sample["source_text"][:1200],
                        "```",
                        "",
                    ]
                )
                count += 1
                break
        if count >= 5:
            break
    if count == 0:
        lines.append("No exact-match errors found in the pilot sample.")
    (output_dir / "error_examples.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
