"""Purdue GenAI Studio's OpenAI-compatible interface."""

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep

import requests
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "ai_runs"
API = "https://genai.rcac.purdue.edu/api"
MODELS = RUNS / "available_models.json"
TIMEOUT = 120
MAX_RETRIES = 3


def api_key():
    value = os.environ.get("GENAI_API_KEY")
    if value is None:
        value = dotenv_values(ROOT / ".env", interpolate=False).get("GENAI_API_KEY")
    return (value or "").strip()


def request_headers(key):
    return {"Authorization": f"Bearer {key}"}


def utc_now():
    return datetime.now(timezone.utc)


def write_call_log(record, directory=RUNS):
    directory.mkdir(parents=True, exist_ok=True)
    while True:
        path = directory / utc_now().strftime("%Y%m%d-%H%M%S.json")
        try:
            with path.open("x", encoding="utf-8") as log:
                json.dump(record, log, ensure_ascii=False, indent=2)
                log.write("\n")
            return path.name
        except FileExistsError:
            sleep(0.1)


def _model_size(model_id):
    sizes = re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)\s*b\b", model_id.lower())
    return max(map(float, sizes), default=0.0)


def discover_models():
    key = api_key()
    if not key:
        raise ValueError("Set GENAI_API_KEY to query Purdue GenAI Studio.")
    endpoint = f"{API}/models"
    start = monotonic()
    raw = None
    error = None
    selected = None
    ids = []
    try:
        response = requests.get(endpoint, headers=request_headers(key), timeout=TIMEOUT)
        raw = response.text.replace(key, "[REDACTED]")
        if not response.ok:
            raise ValueError(f"Purdue model discovery returned HTTP {response.status_code}.")
        result = json.loads(raw)
        models = result.get("data") if isinstance(result, dict) else None
        if not isinstance(models, list):
            raise ValueError("Purdue model discovery returned no model list.")
        ids = sorted({row["id"] for row in models if isinstance(row, dict) and isinstance(row.get("id"), str)})
        if "gpt-oss:120b" in ids:
            selected, reason = "gpt-oss:120b", "Preferred model was listed."
        else:
            text = [name for name in ids if _model_size(name) and not re.search(
                r"embed|rerank|whisper|speech|image|audio|vision|(?:^|[-:])vl(?:[-:]|$)", name, re.I,
            )]
            if not text:
                raise ValueError("No listed text model has a comparable parameter size in its model ID.")
            selected = max(text, key=lambda name: (_model_size(name), name))
            reason = "Preferred model absent. Selected the largest comparable text model by parameter count in its ID."
    except requests.RequestException:
        error = "Purdue model discovery request failed."
    except ValueError as exc:
        error = str(exc)
    finally:
        record = {
            "endpoint": endpoint, "timestamp_utc": utc_now().isoformat(),
            "model_id": selected, "prompt_sha256": None, "full_prompt_text": None,
            "raw_response": raw, "latency_seconds": monotonic() - start, "retries": 0,
            "error": error,
        }
        log = write_call_log(record)
    result = {
        "available_models": ids, "selected_model": selected,
        "selection_reason": reason if selected else None, "error": error,
        "timestamp_utc": record["timestamp_utc"], "endpoint": endpoint, "call_log": log,
    }
    MODELS.write_text(json.dumps(result, indent=2) + "\n")
    if error:
        raise ValueError(error)
    return result


def call_genai(messages, model, response_schema, *, log_directory=RUNS):
    """Call chat completions and preserve a credential-redacted attempt trace."""
    key = api_key()
    if not key:
        raise ValueError("Set GENAI_API_KEY to run Purdue GenAI Studio live.")
    endpoint = f"{API}/chat/completions"
    prompt = json.dumps(messages, ensure_ascii=False, separators=(",", ":"))
    if key in prompt or key in model:
        raise ValueError("The request contains credential text.")
    prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
    payload = {
        "model": model, "messages": messages, "stream": False, "temperature": 0,
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "analyst_chat" if "answer" in response_schema["properties"] else "margin_evidence",
            "strict": True, "schema": response_schema,
        }},
    }
    started = monotonic()
    timestamp = utc_now().isoformat()
    attempts = []
    raw = None
    content = error = None
    for retry in range(MAX_RETRIES + 1):
        attempt_start = monotonic()
        status = None
        try:
            response = requests.post(endpoint, headers=request_headers(key), json=payload, timeout=TIMEOUT)
            status = response.status_code
            raw = response.text.replace(key, "[REDACTED]")
            try:
                result = json.loads(raw)
            except json.JSONDecodeError:
                result = None
            if response.ok and isinstance(result, dict) and result.get("choices"):
                try:
                    content = result["choices"][0]["message"]["content"]
                except (KeyError, IndexError, TypeError):
                    content = None
            if isinstance(content, str) and content.strip():
                error = None
            elif response.ok or status == 429:
                error = "Purdue GenAI Studio returned null or missing choices/content."
            else:
                error = f"Purdue GenAI Studio returned HTTP {status}."
        except requests.RequestException:
            raw = None
            error = "Purdue GenAI Studio request failed or timed out."
        attempts.append({
            "http_status": status, "raw_response": raw, "error": error,
            "latency_seconds": monotonic() - attempt_start,
        })
        if error is None or (status is not None and status >= 400 and status != 429):
            break
        if retry < MAX_RETRIES:
            sleep(2 ** retry)
    record = {
        "model_id": model, "endpoint": endpoint, "timestamp_utc": timestamp,
        "prompt_sha256": prompt_hash, "full_prompt_text": prompt, "raw_response": raw,
        "latency_seconds": monotonic() - started, "retries": len(attempts) - 1,
        "attempts": attempts, "error": error,
    }
    log = write_call_log(record, log_directory)
    if error:
        raise ValueError(f"{error} Attempts: {len(attempts)}. Call log: {log}")
    return {"content": content, "model": model, "timestamp_utc": timestamp, "prompt_sha256": prompt_hash, "call_log": log}
