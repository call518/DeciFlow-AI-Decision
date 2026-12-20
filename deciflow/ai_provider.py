"""Provider settings and transport shared by Criteria and result analysis."""

import json
import os
from typing import Any

import httpx

OPENAI = "https://api.openai.com/v1"
LOCAL_ENDPOINTS = (
    "http://127.0.0.1:11434",
    "http://localhost:11434",
    "http://host.docker.internal:11434",
    "http://ollama:11434",
)
FEATURES = ("CRITERIA", "ANALYSIS")
DEFAULTS = {
    f"{feature}_{key}": value
    for feature in FEATURES
    for key, value in {
        "PROVIDER": "OpenAI",
        "OPENAI_MODEL": "gpt-5.6-terra",
        "OLLAMA_MODEL": "",
        "OLLAMA_ENDPOINT": LOCAL_ENDPOINTS[0],
        "TIMEOUT": "600",
    }.items()
}


def configuration(feature: str, values: dict[str, str]) -> dict[str, Any]:
    """Validate one saved selection and describe it without credentials."""
    provider = values[f"{feature}_PROVIDER"]
    if provider not in ("OpenAI", "Ollama"):
        raise ValueError("Select OpenAI or Ollama.")
    endpoint = values[f"{feature}_OLLAMA_ENDPOINT"]
    if endpoint not in LOCAL_ENDPOINTS:
        raise ValueError("Select a supported local Ollama endpoint.")
    timeout = values[f"{feature}_TIMEOUT"]
    if not timeout.isdecimal() or not 1 <= int(timeout) <= 900:
        raise ValueError("AI timeout must be between 1 and 900 seconds.")
    model = values[f"{feature}_{provider.upper()}_MODEL"]
    if not model or any(c.isspace() for c in model) or len(model) > 256:
        raise ValueError("Select a valid AI model.")
    if provider == "Ollama" and is_cloud(model):
        raise ValueError("Select a local Ollama model.")
    return {
        "provider": provider,
        "model": model,
        "endpoint": OPENAI if provider == "OpenAI" else endpoint,
        "timeout": int(timeout),
        "available": provider == "Ollama"
        or bool(os.getenv("OPENAI_API_KEY", "").strip()),
    }


def is_cloud(model: str) -> bool:
    return model.lower().endswith(
        ("-cloud", ":cloud", ":cloud:latest", "-cloud:latest")
    )


def openai_headers() -> dict[str, str]:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise ValueError("Configure OPENAI_API_KEY in .env.")
    return {"Authorization": f"Bearer {key}"}


async def local_models(client: httpx.AsyncClient, endpoint: str) -> list[str]:
    if endpoint not in LOCAL_ENDPOINTS:
        raise ValueError("Select a supported local Ollama endpoint.")
    response = await client.get(endpoint + "/api/tags", timeout=10)
    response.raise_for_status()
    rows = response.json()["models"]
    if not isinstance(rows, list):
        raise TypeError("Invalid Ollama model list.")
    return sorted(
        {
            row["name"]
            for row in rows
            if isinstance(row, dict)
            and isinstance(row.get("name"), str)
            and not is_cloud(row["name"])
            and not row.get("remote_model")
            and not row.get("remote_host")
        }
    )


async def probe(provider: str, endpoint: str) -> list[str]:
    """Test the selected service without inference or sending samples."""
    async with httpx.AsyncClient(timeout=10, trust_env=provider == "OpenAI") as client:
        if provider == "Ollama":
            return await local_models(client, endpoint)
        if provider != "OpenAI":
            raise ValueError("Select OpenAI or Ollama.")
        response = await client.get(OPENAI + "/models", headers=openai_headers())
        response.raise_for_status()
        if not isinstance(response.json()["data"], list):
            raise TypeError("Invalid model list.")
        return []


async def complete(
    config: dict[str, Any],
    instructions: str,
    data: str,
    limit: int,
    schema: dict[str, Any] | None = None,
) -> tuple[str, dict[str, Any]]:
    """Make one inference request to the selected provider without failover."""
    model = config["model"]
    endpoint = config["endpoint"]
    if config["provider"] == "Ollama":
        async with httpx.AsyncClient(
            timeout=config["timeout"], trust_env=False
        ) as client:
            if model not in await local_models(client, endpoint):
                raise ValueError("Refresh the local Ollama model list.")
            body: dict[str, Any] = {
                "model": model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": data},
                ],
                "options": {"num_predict": limit, "temperature": 0},
            }
            if schema:
                body["format"] = schema
                body["messages"][0]["content"] += (
                    "\nReturn JSON using this schema:\n" + json.dumps(schema)
                )
            response = await client.post(endpoint + "/api/chat", json=body)
        response.raise_for_status()
        payload = response.json()
        if (
            not isinstance(payload, dict)
            or payload.get("done") is not True
            or payload.get("done_reason") != "stop"
            or payload.get("error")
        ):
            raise ValueError("Ollama did not complete the response.")
        text = payload["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Ollama returned no text.")
        inputs = payload.get("prompt_eval_count")
        outputs = payload.get("eval_count")
        usage = {"input_tokens": inputs, "output_tokens": outputs}
        if type(inputs) is int and type(outputs) is int:
            usage["total_tokens"] = inputs + outputs
        return text, {
            "provider": "Ollama",
            "model": payload.get("model"),
            "status": "completed",
            "usage": usage,
            "createdAt": payload.get("created_at"),
        }

    if config["provider"] != "OpenAI":
        raise ValueError("Select OpenAI or Ollama.")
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
