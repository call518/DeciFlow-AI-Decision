"""Provider settings and transport shared by Criteria and result analysis."""

import os
from typing import Any
from urllib.parse import urlsplit

import httpx

OPENAI = "https://api.openai.com/v1"
OPENAI_COMPATIBLE = "OpenAI Compatible"
FEATURES = ("CRITERIA", "ANALYSIS")
DUMMY_API_KEY = "dummy"
COMPATIBLE_DEFAULT = "http://host.docker.internal:11434/v1"
DEFAULTS = {
    f"{feature}_{key}": value
    for feature in FEATURES
    for key, value in {
        "PROVIDER": OPENAI_COMPATIBLE,
        "OPENAI_MODEL": "gpt-5.6-terra",
        "OPENAI_ALIAS": "OpenAI",
        "COMPATIBLE_MODEL": "gemma4:e4b",
        "COMPATIBLE_ALIAS": "Ollama",
        "COMPATIBLE_ENDPOINT": COMPATIBLE_DEFAULT,
        "TIMEOUT": "600",
    }.items()
}


def compatible_endpoint(value: object) -> str:
    """Validate a compatible API base URL without embedded credentials."""
    if not isinstance(value, str):
        raise TypeError("Enter an HTTP(S) API URL.")
    url = value.strip().rstrip("/")
    parsed = urlsplit(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or any(char.isspace() or ord(char) < 32 or char in "\\?#" for char in url)
    ):
        raise ValueError(
            "Enter an HTTP(S) API URL without credentials, query, or fragment."
        )
    _ = parsed.port
    if parsed.hostname.rstrip(".").lower() == "api.openai.com":
        raise ValueError("Select OpenAI for the official OpenAI API address.")
    return url


def api_key(value: object) -> str:
    """Validate the optional compatible bearer key without echoing it."""
    if not isinstance(value, str):
        raise TypeError("Enter a valid compatible API key.")
    key = value.strip()
    if len(key) > 2000 or any(not 33 <= ord(char) <= 126 for char in key):
        raise ValueError("Enter a valid compatible API key.")
    return key or DUMMY_API_KEY


def configuration(feature: str, values: dict[str, str]) -> dict[str, Any]:
    """Validate one saved selection and describe it without credentials."""
    provider = values[f"{feature}_PROVIDER"]
    if provider not in ("OpenAI", OPENAI_COMPATIBLE):
        raise ValueError("Select OpenAI or OpenAI Compatible.")
    compatible = provider == OPENAI_COMPATIBLE
    prefix = f"{feature}_{'COMPATIBLE' if compatible else 'OPENAI'}"
    alias = values[prefix + "_ALIAS"].strip()
    if compatible and len(alias) < 3:
        raise ValueError(
            "Enter an alias of at least 3 characters for OpenAI Compatible."
        )
    alias = alias or "OpenAI"
    if len(alias) > 80 or not alias.isprintable():
        raise ValueError("Enter an alias of at most 80 printable characters.")
    timeout = values[f"{feature}_TIMEOUT"]
    if not timeout.isdecimal() or not 1 <= int(timeout) <= 900:
        raise ValueError("AI timeout must be between 1 and 900 seconds.")
    model = values[prefix + "_MODEL"]
    if not model or any(c.isspace() for c in model) or len(model) > 256:
        raise ValueError("Select a valid AI model.")
    return {
        "provider": provider,
        "alias": alias,
        "model": model,
        "endpoint": compatible_endpoint(values[prefix + "_ENDPOINT"])
        if compatible
        else OPENAI,
        "timeout": int(timeout),
        "available": compatible or bool(os.getenv("OPENAI_API_KEY", "").strip()),
    }


def openai_headers() -> dict[str, str]:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise ValueError("Configure OPENAI_API_KEY in .env.")
    return {"Authorization": f"Bearer {key}"}


async def probe(provider: str, endpoint: str, key: str = DUMMY_API_KEY) -> list[str]:
    """List models without inference or sending samples."""
    if provider == "OpenAI":
        endpoint, headers = OPENAI, openai_headers()
    elif provider == OPENAI_COMPATIBLE:
        endpoint = compatible_endpoint(endpoint)
        headers = {"Authorization": f"Bearer {api_key(key)}"}
    else:
        raise ValueError("Select OpenAI or OpenAI Compatible.")
    async with httpx.AsyncClient(timeout=10, trust_env=provider == "OpenAI") as client:
        response = await client.get(endpoint + "/models", headers=headers)
    response.raise_for_status()
    rows = response.json()["data"]
    if not isinstance(rows, list):
        raise TypeError("Invalid model list.")
    return sorted(
        {
            row["id"]
            for row in rows
            if isinstance(row, dict) and isinstance(row.get("id"), str)
        }
    )


async def _complete_compatible(
    config: dict[str, Any],
    instructions: str,
    data: str,
    limit: int,
    schema: dict[str, Any] | None,
    key: str,
) -> tuple[str, dict[str, Any]]:
    endpoint = compatible_endpoint(config["endpoint"])
    body: dict[str, Any] = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": data},
        ],
        "max_tokens": limit,
    }
    if schema:
        body["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "criteria", "strict": True, "schema": schema},
        }
    async with httpx.AsyncClient(timeout=config["timeout"], trust_env=False) as client:
        response = await client.post(
            endpoint + "/chat/completions",
            headers={"Authorization": f"Bearer {api_key(key)}"},
            json=body,
        )
    if not response.is_success:
        raise ValueError(
            f"OpenAI-compatible API request failed (HTTP {response.status_code})."
        )
    payload = response.json()
    choices = payload.get("choices") if isinstance(payload, dict) else None
    choice = choices[0] if isinstance(choices, list) and len(choices) == 1 else {}
    message = choice.get("message") if isinstance(choice, dict) else None
    if not isinstance(message, dict):
        raise TypeError("OpenAI-compatible API returned an invalid message.")
    text = message.get("content")
    if (
        not isinstance(text, str)
        or not text.strip()
        or message.get("refusal")
        or choice.get("finish_reason") != "stop"
    ):
        raise ValueError("OpenAI-compatible API returned no complete response.")
    usage = payload.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    return text, {
        "provider": OPENAI_COMPATIBLE,
        "model": payload.get("model"),
        "status": "completed",
        "responseId": payload.get("id"),
        "requestId": response.headers.get("x-request-id"),
        "usage": {
            "input_tokens": usage.get("prompt_tokens"),
            "output_tokens": usage.get("completion_tokens"),
            "total_tokens": usage.get("total_tokens"),
            "input_tokens_details": usage.get("prompt_tokens_details"),
            "output_tokens_details": usage.get("completion_tokens_details"),
        },
    }


async def complete(
    config: dict[str, Any],
    instructions: str,
    data: str,
    limit: int,
    schema: dict[str, Any] | None = None,
    key: str = DUMMY_API_KEY,
) -> tuple[str, dict[str, Any]]:
    """Make one inference request to the selected provider without failover."""
    model = config["model"]
    if config["provider"] == OPENAI_COMPATIBLE:
        return await _complete_compatible(
            config, instructions, data, limit, schema, key
        )
    if config["provider"] != "OpenAI":
        raise ValueError("Select OpenAI or OpenAI Compatible.")
    request: dict[str, Any] = {
        "model": model,
        "store": False,
        "max_output_tokens": limit,
        "instructions": instructions,
        "input": data,
    }
    if schema:
        request["text"] = {
            "format": {
                "type": "json_schema",
                "name": "criteria",
                "strict": True,
                "schema": schema,
            }
        }
    async with httpx.AsyncClient(timeout=config["timeout"]) as client:
        response = await client.post(
            OPENAI + "/responses", headers=openai_headers(), json=request
        )
    if response.status_code != 200:
        raise ValueError(f"OpenAI request failed (HTTP {response.status_code}).")
    payload = response.json()
    if (
        not isinstance(payload, dict)
        or payload.get("status") != "completed"
        or not isinstance(payload.get("output"), list)
    ):
        raise ValueError("OpenAI did not complete the response.")
    texts = []
    for message in payload["output"]:
        if message["type"] != "message":
            continue
        for part in message["content"]:
            if part["type"] == "refusal":
                raise ValueError("OpenAI refused the request.")
            if part["type"] == "output_text":
                texts.append(part["text"])
    if not texts or (schema and len(texts) != 1) or not "".join(texts).strip():
        raise ValueError("OpenAI returned no complete response.")
    return "\n".join(texts), {
        "provider": "OpenAI",
        "model": payload.get("model"),
        "status": payload["status"],
        "responseId": payload.get("id"),
        "requestId": response.headers.get("x-request-id"),
        "createdAt": payload.get("created_at"),
        "serviceTier": payload.get("service_tier"),
        "usage": payload.get("usage") or {},
    }
