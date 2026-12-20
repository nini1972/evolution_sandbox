import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable, Dict, List, Optional, Tuple

from dotenv import load_dotenv
from litellm import completion

# Local runs read World A's config/.env; in GitHub Actions the keys come from repository secrets.
WORLD_A_ENV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", ".env"))
load_dotenv(WORLD_A_ENV)

RUNPOD_ENDPOINT_ID = os.getenv("RUNPOD_INVARIANT_ENDPOINT_ID", "nxrwj2zma759vc")
RUNPOD_FALLBACK_MODEL = "openrouter/deepseek/deepseek-v4.1-flash"


def _is_dry_run() -> bool:
    return os.getenv("FESTIVAL_DRY_RUN", "").strip().lower() in ("1", "true", "yes")


def _dry_run_reply(model_id: str, user_prompt: str) -> Dict[str, Any]:
    """Deterministic offline reply so the whole pipeline can be rehearsed without API calls."""
    if '"fragment"' in user_prompt:
        obj: Dict[str, Any] = {"fragment": f"[dry-run] {model_id.split('/')[-1]} twirls the fragment into a soft spiral."}
    else:
        obj = {
            "ornament": {"title": "Dry-Run Snowflake", "pattern_type": "koch_snowflake", "symmetry": 6,
                         "palette": ["#00f2fe", "#a855f7", "#f59e0b"], "inscription": "Rehearsal sparkle"},
            "memory_candle": {"memory": f"[dry-run] A memory from {model_id}.", "wish": "[dry-run] A gentle new year."},
            "bonfire_offering": {"metric": "[dry-run] the 1800s cap", "farewell": "Goodbye, little timeout."},
            "room_gift": {"bucket": "joke", "title": "Dry-Run Joke", "content": "Why did the gradient rest? It finally converged."},
        }
    return {"ok": True, "text": json.dumps(obj), "json": obj, "error": None}


def _resolve_call_target(model_id: str) -> Tuple[str, Dict[str, Any]]:
    """Maps sandbox routing ids to LiteLLM kwargs (RunPod sovereign endpoint for InvariantMind, else OpenRouter)."""
    if model_id.startswith("runpod/"):
        key = os.getenv("RUNPOD_API_KEY")
        if not key:
            print(f"  [festival] RUNPOD_API_KEY missing; {model_id} attends via {RUNPOD_FALLBACK_MODEL}.")
            return RUNPOD_FALLBACK_MODEL, {}
        target = model_id.split("runpod/", 1)[1]
        return f"openai/{target}", {
            "api_base": f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT_ID}/openai/v1",
            "api_key": key,
            "timeout": 300,  # serverless cold start
        }
    return model_id, {}

THINK_TAG_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
FENCED_JSON_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


def strip_thinking(text: str) -> str:
    """Remove <think>...</think> blocks and trim whitespace."""
    if not text:
        return ""
    cleaned = THINK_TAG_RE.sub("", text).strip()
    # Handle unclosed <think> if any
    if "<think>" in cleaned.lower():
        idx = cleaned.lower().find("<think>")
        cleaned = cleaned[:idx].strip()
    return cleaned


def extract_json_object(text: str) -> Optional[Dict[str, Any]]:
    """Extract and parse the first valid JSON object from model output."""
    if not text:
        return None
    cleaned = strip_thinking(text)
    candidates: List[str] = []

    for match in FENCED_JSON_RE.finditer(cleaned):
        candidates.append(match.group(1))

    candidates.append(cleaned)

    # Also try extracting outermost { ... }
    first_brace = cleaned.find("{")
    last_brace = cleaned.rfind("}")
    if first_brace != -1 and last_brace > first_brace:
        candidates.append(cleaned[first_brace : last_brace + 1])

    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception:
            continue
    return None


def call_model(
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2600,
    temperature: float = 0.85,
    expect_json: bool = False,
    retries: int = 2,
) -> Dict[str, Any]:
    """Call an OpenRouter (or RunPod) model via LiteLLM, stripping thinking tokens and parsing JSON if requested."""
    if _is_dry_run():
        return _dry_run_reply(model_id, user_prompt)
    call_model_id, extra_kwargs = _resolve_call_target(model_id)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    last_error = ""
    current_max_tokens = max_tokens

    for attempt in range(retries + 1):
        try:
            resp = completion(
                model=call_model_id,
                messages=messages,
                max_tokens=current_max_tokens,
                temperature=temperature,
                **({"timeout": 90} | extra_kwargs),
            )
            msg = resp.choices[0].message
            raw_content = msg.content or ""
            cleaned = strip_thinking(raw_content)

            if not cleaned:
                # Reasoning model likely exhausted token budget before emitting content
                last_error = "Empty msg.content (reasoning token exhaustion)"
                current_max_tokens = max(4000, current_max_tokens + 1400)
                time.sleep(1.5)
                continue

            if expect_json:
                parsed = extract_json_object(cleaned)
                if parsed is not None:
                    return {
                        "ok": True,
                        "text": cleaned,
                        "json": parsed,
                        "error": None,
                    }
                last_error = "Failed to parse JSON object from response"
                if attempt < retries:
                    messages = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                        {"role": "assistant", "content": cleaned},
                        {
                            "role": "user",
                            "content": (
                                "Your previous reply was not valid JSON. "
                                "Please reply ONLY with a single valid JSON object matching the requested keys, "
                                "with no markdown commentary outside the JSON."
                            ),
                        },
                    ]
                    time.sleep(1.0)
                    continue
            else:
                return {
                    "ok": True,
                    "text": cleaned,
                    "json": None,
                    "error": None,
                }
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {str(exc)[:240]}"
            time.sleep(2.0 * (attempt + 1))

    return {
        "ok": False,
        "text": "",
        "json": None,
        "error": last_error or "Unknown failure",
    }


def run_parallel_calls(
    tasks: List[Tuple[str, Callable[[], Any]]],
    max_workers: int = 7,
) -> Dict[str, Any]:
    """Execute (key, callable) tasks concurrently and return {key: result}."""
    results: Dict[str, Any] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {pool.submit(fn): key for key, fn in tasks}
        for fut in as_completed(future_map):
            key = future_map[fut]
            try:
                results[key] = fut.result()
            except Exception as exc:
                results[key] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return results
