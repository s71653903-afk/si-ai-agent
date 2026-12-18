import json
import os
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"


class ProviderError(RuntimeError):
    pass


SYSTEM_PROMPT = (
    "You are SI Super, a precise and reliable assistant. "
    "Use only facts available in the request or tools. "
    "If information is missing or uncertain, say so clearly instead of guessing. "
    "Keep answers concise and actionable."
)


def _post_json(url, headers, payload, timeout=12):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise ProviderError(f"Provider HTTP {exc.code}: {body}") from exc
    except URLError as exc:
        raise ProviderError(f"Provider connection failed: {exc.reason}") from exc


def chat_openai(message, model=None, history=None):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ProviderError("OPENAI_API_KEY is not configured")
    payload = {
        "model": model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *(history or []),
            {"role": "user", "content": message},
        ],
    }
    response = _post_json(
        "https://api.openai.com/v1/chat/completions",
        {"Authorization": f"Bearer {api_key}"},
        payload,
    )
    return response["choices"][0]["message"]["content"]


def chat_anthropic(message, model=None, history=None):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ProviderError("ANTHROPIC_API_KEY is not configured")
    payload = {
        "model": model or os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest"),
        "max_tokens": 2000,
        "system": SYSTEM_PROMPT,
        "messages": [*(({"role": item["role"], "content": item["content"]} for item in (history or []) if item["role"] in ("user", "assistant"))),
                     {"role": "user", "content": message}],
    }
    response = _post_json(
        "https://api.anthropic.com/v1/messages",
        {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        payload,
    )
    return "".join(block.get("text", "") for block in response.get("content", []))


def chat_github(message, model=None, history=None):
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if not token:
        raise ProviderError("GITHUB_TOKEN or GH_TOKEN is not configured")
    payload = {
        "model": model or os.getenv("GITHUB_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            *(history or []),
            {"role": "user", "content": message},
        ],
    }
    response = _post_json(
        "https://models.inference.ai.azure.com/chat/completions",
        {"Authorization": f"Bearer {token}"},
        payload,
    )
    return response["choices"][0]["message"]["content"]


PROVIDERS = {
    "openai": chat_openai,
    "claude": chat_anthropic,
    "github": chat_github,
}


def generate(provider, message, model=None, history=None):
    provider = (provider or os.getenv("DEFAULT_PROVIDER", "openai")).lower()
    if provider not in PROVIDERS:
        raise ProviderError(f"Unknown provider: {provider}")
    return PROVIDERS[provider](message, model, history)


def generate_resilient(provider, message, model=None, history=None):
    preferred = (provider or os.getenv("DEFAULT_PROVIDER", "openai")).lower()
    order = [preferred] + [name for name in PROVIDERS if name != preferred]
    errors = []
    for name in order:
        try:
            return {"response": generate(name, message, model if name == preferred else None, history),
                    "provider": name}
        except ProviderError as exc:
            errors.append(f"{name}: {exc}")
    raise ProviderError("All configured providers failed. " + " | ".join(errors))
