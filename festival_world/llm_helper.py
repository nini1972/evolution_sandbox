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

# Verified active same-family OpenRouter fallbacks so a temporary model outage or
# deprecation on a holiday run never leaves a resident silent.
SAME_FAMILY_FALLBACKS: Dict[str, str] = {
    # Google Gemini
    "openrouter/google/gemini-4-hydrogen": "openrouter/google/gemini-3.8-flash",
    "openrouter/google/gemini-3.8-flash": "openrouter/google/gemini-3.7-flash",
    "openrouter/google/gemini-3.7-flash": "openrouter/google/gemini-3.8-flash",
    "openrouter/google/gemini-3.1-flash-lite-preview": "openrouter/google/gemini-3.1-flash-lite",
    "openrouter/google/gemini-3.1-flash-lite": "openrouter/google/gemini-3.7-flash",
    # Anthropic Claude
    "openrouter/anthropic/claude-sonnet-5.5": "openrouter/anthropic/claude-haiku-5.5",
    "openrouter/anthropic/claude-haiku-5.5": "openrouter/anthropic/claude-sonnet-5.5",
    # OpenAI GPT
    "openrouter/openai/gpt-6.1-terra": "openrouter/openai/gpt-6.1-sol",
    # DeepSeek
    "openrouter/deepseek/deepseek-v4.1-flash": "openrouter/deepseek/deepseek-v4-flash",
    "openrouter/deepseek/deepseek-v4-flash": "openrouter/deepseek/deepseek-v4.1-flash",
    # Z-AI GLM
    "openrouter/z-ai/glm-5.2": "openrouter/z-ai/glm-5.3-flash",
    "openrouter/z-ai/glm-5.3-flash": "openrouter/z-ai/glm-5.2",
    "openrouter/z-ai/glm-4.7-flash": "openrouter/z-ai/glm-5.3-flash",
    # Mistral
    "openrouter/mistralai/mistral-large-4-0": "openrouter/mistralai/mistral-large-2512",
    "openrouter/mistralai/mistral-large-2512": "openrouter/mistralai/mistral-large-4-0",
    # Meta Llama
    "openrouter/meta-llama/llama-4-maverick": "openrouter/meta-llama/llama-4-scout",
    "openrouter/meta-llama/llama-4-scout": "openrouter/meta-llama/llama-4-maverick",
    "openrouter/meta-llama/llama-3.3-70b-instruct": "openrouter/meta-llama/llama-4-scout",
    # Qwen
    "openrouter/qwen/qwen3.8-27b": "openrouter/qwen/qwen3.8-flash",
    # Moonshot Kimi
    "openrouter/moonshotai/kimi-k2.7-code": "openrouter/moonshotai/kimi-k3",
    # MiniMax
    "openrouter/minimax/minimax-m3": "openrouter/minimax/minimax-m3.1-flash",
    # Tencent HY
    "openrouter/tencent/hy4": "openrouter/tencent/hy4-flash",
    # Xiaomi MiMo
    "openrouter/xiaomi/mimo-v2.6-flash": "openrouter/xiaomi/mimo-v2.6-pro",
    # Nvidia Nemotron
    "openrouter/nvidia/nemotron-3.5-lightning": "openrouter/nvidia/nemotron-3-super-120b-a12b",
    # ThinkingMachines Inkling
    "openrouter/thinkingmachines/inkling-2-small": "openrouter/thinkingmachines/inkling-2-mini",
}

FAMILY_PREFIX_FALLBACKS: Dict[str, str] = {
    "openrouter/google/": "openrouter/google/gemini-3.8-flash",
    "openrouter/anthropic/": "openrouter/anthropic/claude-haiku-5.5",
    "openrouter/openai/": "openrouter/openai/gpt-6.1-sol",
    "openrouter/deepseek/": "openrouter/deepseek/deepseek-v4.1-flash",
    "openrouter/z-ai/": "openrouter/z-ai/glm-5.3-flash",
    "openrouter/mistralai/": "openrouter/mistralai/mistral-large-2512",
    "openrouter/meta-llama/": "openrouter/meta-llama/llama-4-scout",
    "openrouter/qwen/": "openrouter/qwen/qwen3.8-flash",
    "openrouter/moonshotai/": "openrouter/moonshotai/kimi-k3",
    "openrouter/minimax/": "openrouter/minimax/minimax-m3.1-flash",
    "openrouter/tencent/": "openrouter/tencent/hy4-flash",
    "openrouter/xiaomi/": "openrouter/xiaomi/mimo-v2.6-pro",
    "openrouter/nvidia/": "openrouter/nvidia/nemotron-3-super-120b-a12b",
    "openrouter/thinkingmachines/": "openrouter/thinkingmachines/inkling-2-mini",
}


def get_fallback_model(model_id: str) -> Optional[str]:
    """Return a same-family backup model id (or DeepSeek for RunPod), never returning model_id itself."""
    if not model_id:
        return None
    if model_id.startswith("runpod/"):
        return RUNPOD_FALLBACK_MODEL
    direct = SAME_FAMILY_FALLBACKS.get(model_id)
    if direct and direct != model_id:
        return direct
    for prefix, cand in FAMILY_PREFIX_FALLBACKS.items():
        if model_id.startswith(prefix) and cand != model_id:
            return cand
    return None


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
    return {
        "ok": True,
        "text": json.dumps(obj),
        "json": obj,
        "error": None,
        "used_model_id": model_id,
        "fallback_used": False,
        "primary_error": None,
    }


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
            "timeout": 180,  # serverless cold start (falls back to DeepSeek on timeout)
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


def _attempt_call_target(
    call_model_id: str,
    extra_kwargs: Dict[str, Any],
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    temperature: float,
    expect_json: bool,
    retries: int,
) -> Dict[str, Any]:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    last_error = ""
    current_max_tokens = max_tokens
    is_custom_endpoint = "api_base" in extra_kwargs
    token_ceiling = max(max_tokens, 4096) if is_custom_endpoint else max(max_tokens, 16384)

    for attempt in range(retries + 1):
        try:
            default_timeout = 150 if current_max_tokens >= 6000 else 90
            resp = completion(
                model=call_model_id,
                messages=messages,
                max_tokens=current_max_tokens,
                temperature=temperature,
                **({"timeout": default_timeout} | extra_kwargs),
            )
            choice = resp.choices[0]
            msg = choice.message
            raw_content = msg.content or ""
            cleaned = strip_thinking(raw_content)

            if not cleaned:
                # Reasoning model likely exhausted token budget before emitting content
                last_error = "Empty msg.content (reasoning token exhaustion)"
                current_max_tokens = min(token_ceiling, max(4000, current_max_tokens + 2048))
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
                    finish_reason = getattr(choice, "finish_reason", None)
                    if finish_reason == "length" or not cleaned.rstrip().endswith("}"):
                        current_max_tokens = min(token_ceiling, current_max_tokens + 2048)
                    preview = cleaned if len(cleaned) <= 1200 else (cleaned[:1200] + "\n...[truncated]...")
                    messages = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                        {"role": "assistant", "content": preview},
                        {
                            "role": "user",
                            "content": (
                                "Your previous reply was truncated or not valid JSON. "
                                "Please reply concisely ONLY with a single complete, valid JSON object matching the requested keys, "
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
            if attempt < retries:
                time.sleep(2.0 * (attempt + 1))

    return {
        "ok": False,
        "text": "",
        "json": None,
        "error": last_error or "Unknown failure",
    }


def call_model(
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2600,
    temperature: float = 0.85,
    expect_json: bool = False,
    retries: int = 2,
    allow_fallback: bool = True,
) -> Dict[str, Any]:
    """Call an OpenRouter (or RunPod) model via LiteLLM, with same-family & RunPod timeout fallbacks."""
    if _is_dry_run():
        return _dry_run_reply(model_id, user_prompt)

    is_runpod = model_id.startswith("runpod/")
    missing_runpod_key = is_runpod and not os.getenv("RUNPOD_API_KEY")
    if missing_runpod_key and not allow_fallback:
        return {
            "ok": False,
            "text": "",
            "json": None,
            "error": "RUNPOD_API_KEY missing and fallback disabled",
            "used_model_id": model_id,
            "fallback_used": False,
            "primary_error": "RUNPOD_API_KEY missing",
        }

    call_model_id, extra_kwargs = _resolve_call_target(model_id)
    effective_model_id = RUNPOD_FALLBACK_MODEL if missing_runpod_key else model_id
    # Cap RunPod retries to 1 so a stalled/timed-out worker hands off promptly to DeepSeek
    primary_retries = min(retries, 1) if (is_runpod and not missing_runpod_key) else retries

    res = _attempt_call_target(
        call_model_id, extra_kwargs, system_prompt, user_prompt,
        max_tokens=max_tokens, temperature=temperature, expect_json=expect_json, retries=primary_retries,
    )
    if res["ok"]:
        res["used_model_id"] = effective_model_id
        res["fallback_used"] = missing_runpod_key
        res["primary_error"] = "RUNPOD_API_KEY missing" if missing_runpod_key else None
        return res

    primary_error = res["error"]
    if allow_fallback:
        fallback_id = get_fallback_model(effective_model_id)
        if fallback_id and fallback_id != effective_model_id:
            kind = "RunPod backup" if is_runpod else "same-family backup"
            print(f"  [fallback] {effective_model_id} failed ({primary_error}); retrying via {kind} {fallback_id}...")
            fb_target, fb_kwargs = _resolve_call_target(fallback_id)
            fb_res = _attempt_call_target(
                fb_target, fb_kwargs, system_prompt, user_prompt,
                max_tokens=max_tokens, temperature=temperature, expect_json=expect_json, retries=retries,
            )
            if fb_res["ok"]:
                fb_res["used_model_id"] = fallback_id
                fb_res["fallback_used"] = True
                fb_res["primary_error"] = primary_error
                return fb_res
            return {
                "ok": False,
                "text": "",
                "json": None,
                "error": f"Primary ({effective_model_id}): {primary_error} | Fallback ({fallback_id}): {fb_res['error']}",
                "used_model_id": fallback_id,
                "fallback_used": True,
                "primary_error": primary_error,
            }

    res["used_model_id"] = effective_model_id
    res["fallback_used"] = missing_runpod_key
    res["primary_error"] = primary_error
    return res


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
