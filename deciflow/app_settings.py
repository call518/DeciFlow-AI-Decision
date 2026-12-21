"""Persist application preferences in the shared SQLite database."""

from threading import Lock

from deciflow import ai_provider
from deciflow.classifier import Result
from deciflow.config_store import save_record
from deciflow.runtime_config import (
    compatible_key,
    effective_values,
    load_application_settings,
    validate_overrides,
)

_settings_lock = Lock()


def load_settings() -> Result:
    """Read preferences, persisting the default page size on first access."""
    return _public_settings(load_application_settings())


def _public_settings(settings: Result) -> Result:
    return {key: value for key, value in settings.items() if key != "aiCredentials"}


def save_settings(value: object) -> Result:
    """Validate and commit supported page sizes."""
    if not isinstance(value, dict) or type(value.get("resultsPerPage")) is not int:
        raise ValueError("Select a valid Results per Page value.")
    if value["resultsPerPage"] not in {10, 30, 50, 100}:
        raise ValueError("Results per Page must be 10, 30, 50, or 100.")
    updates = value.get("compatibleKeys", {})
    if not isinstance(updates, dict) or set(updates) - set(ai_provider.FEATURES):
        raise ValueError("Provide valid compatible API keys.")
    updates = {feature: ai_provider.api_key(key) for feature, key in updates.items()}
    with _settings_lock:
        settings = load_application_settings()
        settings["resultsPerPage"] = value["resultsPerPage"]
        if "runtimeOverrides" in value:
            overrides = validate_overrides(value["runtimeOverrides"])
            values = effective_values(overrides)
            credentials = {}
            for feature in ai_provider.FEATURES:
                endpoint = values[f"{feature}_COMPATIBLE_ENDPOINT"]
                key = updates.get(feature, compatible_key(settings, feature, endpoint))
                if key != ai_provider.DUMMY_API_KEY:
                    credentials[feature] = {"endpoint": endpoint, "key": key}
            settings.update(runtimeOverrides=overrides, aiCredentials=credentials)
        elif updates:
            raise ValueError("Save compatible API keys with their settings.")
        save_record("settings", "application", settings)
    return _public_settings(settings)
