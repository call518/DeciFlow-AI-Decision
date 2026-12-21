"""Describe non-secret runtime overrides and their environment fallbacks."""

import os
import re
from typing import Any

from deciflow import ai_provider
from deciflow.config_store import load_records
from deciflow.paths import RESOURCE_ROOT

FIELDS: dict[str, tuple[str, str, str, list[str] | None, str]] = {
    "DECISION_ENGINE": (
        "Decision Engine",
        "Engine",
        "laya",
        ["laya", "jev"],
        "Select the engine for new runs. Jev usage incurs charges. No automatic fallback.",
    ),
    "LAYA_API_URL": (
        "API URL",
        "Laya",
        "http://127.0.0.1:8000/v1/systemone",
        None,
        "Full decision URL, including /v1/systemone. This selects a server; it does not start or configure it.",
    ),
    "LAYA_MODEL": (
        "Model",
        "Laya",
        "multilingual",
        None,
        "Built-ins: english, multilingual, typed-decisions. Custom names must already be registered on the Laya server.",
    ),
    "LAYA_MAX_TOKENS": (
        "Total Token Budget",
        "Laya",
        "",
        None,
        "Blank selects the built-in model window automatically: English 512, others 8192. Custom models require an explicit verified budget.",
    ),
    "LAYA_HEAD_TOKENS": (
        "Question Token Budget",
        "Laya",
        "256",
        None,
        "Positive and below the total budget. Remote server limits also apply. Larger questions leave less room for input.",
    ),
    "LAYA_CONCURRENCY": (
        "Concurrent Requests",
        "Laya",
        "4",
        None,
        "Positive simultaneous requests per run, shared across its Hosts. This does not change server workers or GPU parallelism.",
    ),
    "JEV_MODEL": (
        "Model",
        "Jev",
        "jev-1.13.0",
        None,
        "Use a pinned version for repeatable evaluation. jev-latest and jev-preview aliases can change. Availability depends on the account.",
    ),
    "JEV_MAX_INPUT_BYTES": (
        "Request Byte Budget",
        "Jev",
        "30000",
        None,
        "1–30000 UTF-8 JSON bytes including questions. This is a conservative byte guard, not a token allocation. Oversized events are retained for review.",
    ),
    "JEV_CONCURRENCY": (
        "Concurrent Requests",
        "Jev",
        "4",
        None,
        "Positive simultaneous requests per run. Other Tasks have independent limits.",
    ),
}


def load_overrides() -> dict[str, str]:
    """Read saved overrides without exposing credentials."""
    return load_application_settings().get("runtimeOverrides", {})


def load_application_settings() -> dict[str, Any]:
    """Read a single settings snapshot, including server-only credentials."""
    return load_records("settings", {"application": {"resultsPerPage": 30}})[
        "application"
    ]


def compatible_key(settings: dict[str, Any], feature: str, endpoint: str) -> str:
    """Use a saved credential only for the feature and address it belongs to."""
    credential = settings.get("aiCredentials", {}).get(feature, {})
    if credential.get("endpoint") == endpoint:
        return credential["key"]
    return ai_provider.DUMMY_API_KEY


def ai_configuration(feature: str) -> tuple[dict[str, Any], str]:
    """Read public AI settings and their bound key from one database snapshot."""
    settings = load_application_settings()
    config = ai_provider.configuration(
        feature, effective_values(settings.get("runtimeOverrides", {}))
    )
    key = compatible_key(settings, feature, config["endpoint"])
    return config, key


def effective_values(overrides: dict[str, str] | None = None) -> dict[str, str]:
    """Resolve UI overrides, environment values, then built-in defaults."""
    saved = load_overrides() if overrides is None else overrides
    values = {
        **{
            key: saved.get(key, os.getenv(key, str(field[2])))
            for key, field in FIELDS.items()
        },
        **{
            key: saved.get(key, default)
            for key, default in ai_provider.DEFAULTS.items()
        },
    }
    for feature in ai_provider.FEATURES:
        endpoint = saved.get(f"{feature}_OPENAI_ENDPOINT", ai_provider.OPENAI)
        if values[f"{feature}_PROVIDER"] == "OpenAI" and endpoint != ai_provider.OPENAI:
            # Require a fresh selection before a formerly custom URL becomes official.
            values[f"{feature}_PROVIDER"] = ""
    return values


def configuration_description(language: str = "en") -> dict[str, Any]:
    """Return editable fields and safe environment-only information."""
    settings = load_application_settings()
    overrides = settings.get("runtimeOverrides", {})
    values = effective_values(overrides)
    references: dict[str, str] = {}
    comments: list[str] = []
    korean: list[str] = []
    for line in (RESOURCE_ROOT / ".env.example").read_text().splitlines():
        if line.startswith("#"):
            text = line.lstrip("# ")
            if re.search(r"[가-힣]", text):
                korean.append(text)
            elif text:
                comments.append(text)
        elif "=" in line:
            lines = korean if language == "ko" and korean else comments
            references[line.split("=", 1)[0]] = "\n".join(lines)
        if not line.startswith("#"):
            comments.clear()
            korean.clear()
    fields = []
    for key, (label, group, default, options, help_text) in FIELDS.items():
        fields.append(
            {
                "key": key,
                "label": label,
                "group": group,
                "options": options,
                "help": help_text,
                "reference": references.get(key, ""),
                "value": values[key],
                "fallback": os.getenv(key, str(default)),
                "source": "UI Override"
                if key in overrides
                else "Environment"
                if key in os.environ
                else "Default",
            }
        )
    environment = []
    for key in [
        "PORT",
        "DECIFLOW_DATA_DIR",
        "DECIFLOW_LOG_DIR",
        "DECIFLOW_CSRF_TRUSTED_ORIGINS",
        "COMPOSE_PROFILES",
    ]:
        environment.append(
            {
                "key": key,
                "help": references.get(key, ""),
                "value": os.getenv(key, "Not Set"),
                "application": "Container Recreation / Process Restart",
            }
        )
    return {
        "fields": fields,
        "ai": {key: values[key] for key in ai_provider.DEFAULTS},
        "compatibleDefault": ai_provider.COMPATIBLE_DEFAULT,
        "compatibleKeys": {
            feature: compatible_key(
                settings, feature, values[f"{feature}_COMPATIBLE_ENDPOINT"]
            )
            != ai_provider.DUMMY_API_KEY
            for feature in ai_provider.FEATURES
        },
        "openaiEndpoint": ai_provider.OPENAI,
        "overrides": overrides,
        "environment": environment,
        "credentialReferences": {
            key: references.get(key, "")
            for key in ["LAYA_API_KEY", "JEV_API_KEY", "OPENAI_API_KEY"]
        },
        "credentials": {
            key: bool(os.getenv(key, "").strip())
            for key in ["LAYA_API_KEY", "JEV_API_KEY", "OPENAI_API_KEY"]
        },
    }


def validate_overrides(value: object) -> dict[str, str]:
    """Validate all effective settings before one atomic preference save."""
    from deciflow.config import get_engine

    if (
        not isinstance(value, dict)
        or set(value) - FIELDS.keys() - ai_provider.DEFAULTS.keys()
    ):
        raise ValueError("Provide only supported runtime settings.")
    if any(not isinstance(item, str) or len(item) > 2000 for item in value.values()):
        raise ValueError(
            "Runtime settings must be strings of at most 2,000 characters."
        )
    overrides = {key: item.strip() for key, item in value.items()}
    values = effective_values(overrides)
    selected = get_engine(values)
    for name in ("laya", "jev"):
        get_engine({**values, "DECISION_ENGINE": name})
    if selected.name == "jev" and not selected.api_key:
        raise ValueError("Configure JEV_API_KEY in .env before selecting Jev.")
    for feature in ai_provider.FEATURES:
        key = f"{feature}_COMPATIBLE_ENDPOINT"
        if key in overrides:
            overrides[key] = ai_provider.compatible_endpoint(overrides[key])
        ai_provider.configuration(feature, values)
    return overrides
