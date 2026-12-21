"""Verify safe runtime settings, atomic saves, and per-execution isolation."""

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from deciflow import server
from deciflow.app_settings import load_settings, save_settings
from deciflow.config import get_engine, get_model
from deciflow.runtime_config import configuration_description, effective_values


def test_ai_timeout_defaults_and_explicit_values() -> None:
    defaults = effective_values({})
    assert defaults["CRITERIA_TIMEOUT"] == defaults["ANALYSIS_TIMEOUT"] == "600"
    saved = effective_values({"CRITERIA_TIMEOUT": "120", "ANALYSIS_TIMEOUT": "300"})
    assert saved["CRITERIA_TIMEOUT"] == "120"
    assert saved["ANALYSIS_TIMEOUT"] == "300"


def test_ai_defaults_on_fresh_install_and_after_reset():
    from deciflow.reset import reset_data, reset_directory
    from deciflow.runtime_config import ai_configuration

    expected = {
        "provider": "OpenAI Compatible",
        "alias": "Ollama",
        "endpoint": "http://host.docker.internal:11434/v1",
        "model": "gemma4:e4b",
        "timeout": 600,
        "available": True,
    }
    for feature in ("CRITERIA", "ANALYSIS"):
        assert ai_configuration(feature) == (expected, "dummy")
    save_settings(
        {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "CRITERIA_PROVIDER": "OpenAI",
                "ANALYSIS_TIMEOUT": "42",
            },
        }
    )
    assert ai_configuration("CRITERIA")[0]["provider"] == "OpenAI"
    assert ai_configuration("ANALYSIS")[0]["timeout"] == 42
    reset_data(reset_directory())
    for feature in ("CRITERIA", "ANALYSIS"):
        assert ai_configuration(feature) == (expected, "dummy")


def test_old_custom_openai_endpoint_requires_new_provider_selection():
    previous = {
        "ANALYSIS_PROVIDER": "OpenAI",
        "ANALYSIS_OPENAI_ENDPOINT": "http://old.test/v1",
    }
    assert effective_values(previous)["ANALYSIS_PROVIDER"] == ""
    assert effective_values({})["ANALYSIS_PROVIDER"] == "OpenAI Compatible"


def test_overrides_persist_and_engine_budgets_are_frozen() -> None:
    save_settings(
        {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "DECISION_ENGINE": "laya",
                "LAYA_MODEL": "english",
                "LAYA_HEAD_TOKENS": "192",
                "LAYA_CONCURRENCY": "2",
            },
        }
    )
    first = get_engine()
    assert first.context_tokens == 512 and first.head_tokens == 192
    assert first.concurrency == 2
    save_settings(
        {
            "resultsPerPage": 50,
            "runtimeOverrides": {
                "DECISION_ENGINE": "jev",
                "JEV_MAX_INPUT_BYTES": "12000",
            },
        }
    )
    second = get_engine()
    assert second.name == "jev" and second.input_bytes == 12000
    save_settings({"resultsPerPage": 10, "runtimeOverrides": {}})
    assert first.context_tokens == 512 and first.head_tokens == 192
    assert second.input_bytes == 12000
    assert load_settings()["runtimeOverrides"] == {}
    assert effective_values()["DECISION_ENGINE"] == "jev"


@pytest.mark.parametrize(
    "overrides",
    [
        {"JEV_API_KEY": "do-not-store"},
        {"PORT": "5000"},
        {"DECISION_ENGINE": "other"},
        {"LAYA_MODEL": "english", "LAYA_HEAD_TOKENS": "512"},
        {"LAYA_API_URL": "https://user:password@example.invalid/v1/systemone"},
        {"JEV_CONCURRENCY": "0"},
        {"JEV_MAX_INPUT_BYTES": "30001"},
        {"CRITERIA_PROVIDER": "OpenAI", "CRITERIA_OPENAI_MODEL": ""},
        {"ANALYSIS_PROVIDER": "Ollama"},
        {"ANALYSIS_TIMEOUT": "0"},
        {"CRITERIA_COMPATIBLE_ENDPOINT": "http://user:secret@example.com"},
        {
            "CRITERIA_PROVIDER": "OpenAI Compatible",
            "CRITERIA_COMPATIBLE_MODEL": "local",
            "CRITERIA_COMPATIBLE_ALIAS": "AI",
        },
        {"LAYA_HEAD_TOKENS": True},
    ],
)
def test_invalid_settings_never_partially_save(overrides: dict[str, Any]) -> None:
    before = load_settings()
    with pytest.raises(ValueError):
        save_settings({"resultsPerPage": 100, "runtimeOverrides": overrides})
    assert load_settings() == before


def test_missing_paid_key_blocks_explicit_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("JEV_API_KEY", raising=False)
    with pytest.raises(ValueError, match="JEV_API_KEY"):
        save_settings(
            {"resultsPerPage": 30, "runtimeOverrides": {"DECISION_ENGINE": "jev"}}
        )


def test_legacy_page_size_save_preserves_runtime_overrides() -> None:
    save_settings(
        {"resultsPerPage": 30, "runtimeOverrides": {"JEV_MODEL": "jev-preview"}}
    )
    save_settings({"resultsPerPage": 10})
    assert get_engine().model == "jev-preview"


@pytest.mark.anyio
async def test_configuration_api_requires_origin_and_never_returns_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "private-synthetic-value")
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=server.app), base_url="http://localhost"
    ) as client:
        assert (await client.post("/api/configuration")).status_code == 403
        client.headers["Origin"] = "http://localhost"
        response = await client.post("/api/configuration")
        assert response.status_code == 200
        assert "private-synthetic-value" not in response.text
        assert response.json()["credentials"]["OPENAI_API_KEY"] is True
        localized = await client.post(
            "/api/configuration", headers={"Accept-Language": "ko"}
        )
        assert localized.status_code == 200
        assert "private-synthetic-value" not in localized.text
        engine = localized.json()["fields"][0]
        assert engine["key"] == "DECISION_ENGINE"
        assert "판정 엔진" in engine["reference"]
        assert engine["value"] == response.json()["fields"][0]["value"]
        response = await client.put(
            "/api/configuration",
            json={
                "resultsPerPage": 50,
                "runtimeOverrides": {"DECISION_ENGINE": "laya"},
            },
        )
        assert response.status_code == 200
        assert get_engine().name == "laya"
        assert (
            next(
                field
                for field in response.json()["fields"]
                if field["key"] == "DECISION_ENGINE"
            )["source"]
            == "UI Override"
        )
        server.app.state.restart_requested = True
        assert (await client.put("/api/configuration", json={})).status_code == 409


def test_reference_help_is_from_template_and_contains_no_secret_values() -> None:
    fields = configuration_description()["fields"]
    model = next(field for field in fields if field["key"] == "LAYA_MODEL")
    assert "multilingual" in model["reference"]
    assert "100+ languages" in model["reference"]


@pytest.mark.anyio
async def test_restart_requires_confirmation_and_conflicts_with_reset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = []

    async def shutdown() -> None:
        calls.append(True)

    monkeypatch.setattr(server, "handle_reset_shutdown", shutdown)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=server.app), base_url="http://localhost"
    ) as client:
        assert (await client.post("/api/restart", json={})).status_code == 403
        client.headers["Origin"] = "http://localhost"
        assert (await client.post("/api/restart", json={})).status_code == 400
        assert not calls
        response = await client.post(
            "/api/restart", json={"confirmation": "RESTART DECIFLOW"}
        )
        assert response.status_code == 202 and calls == [True]
        assert (await client.post("/api/restart", json={})).status_code == 409
        assert (
            await client.post("/api/reset", json={"confirmation": "RESET DECIFLOW"})
        ).status_code == 409


@pytest.mark.anyio
async def test_restart_preserves_data_and_suspends_instead_of_stopping(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "data"
    root.mkdir()
    marker = root / "keep"
    marker.write_text("preserve")
    monkeypatch.setenv("DECIFLOW_DATA_DIR", str(root))
    calls = []

    async def initialize() -> None:
        server.load_actions()

    class ActiveJob:
        task: Any = type("Task", (), {"done": lambda self: False})()

        async def suspend(self) -> None:
            calls.append("suspend")

        async def stop(self) -> None:
            raise AssertionError("Restart must preserve recoverable runs")

    monkeypatch.setattr(server, "initialize_default_action", initialize)
    monkeypatch.setattr(server, "restart_process", lambda: calls.append("restart"))
    async with server.lifespan(server.app):
        await asyncio.sleep(0.03)
        server.JOBS["synthetic"] = ActiveJob()  # type: ignore[assignment]
        server.app.state.restart_requested = True
    assert calls == ["suspend", "restart"] and marker.read_text() == "preserve"


def test_ui_model_override_does_not_change_separate_laya_server(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LAYA_MODEL", "multilingual")
    save_settings(
        {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "DECISION_ENGINE": "laya",
                "LAYA_MODEL": "english",
                "LAYA_HEAD_TOKENS": "192",
            },
        }
    )
    assert get_engine().model == "english"
    assert get_model("laya") == "multilingual"


@pytest.mark.anyio
async def test_probe_and_save_bind_key_to_compatible_address(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "official-only")
    client = httpx.AsyncClient
    seen = []
    first = "http://provider.test/v1"
    second = "http://other.test/v1"

    def respond(request):
        seen.append((str(request.url), request.headers["Authorization"]))
        return httpx.Response(200, json={"data": [{"id": "local:4b"}]})

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: client(transport=httpx.MockTransport(respond), **kwargs),
    )
    async with client(
        transport=httpx.ASGITransport(app=server.app), base_url="http://test"
    ) as browser:
        path = "/api/ai/probe"
        assert (await browser.post(path, json={})).status_code == 403
        browser.headers["Origin"] = "http://test"
        probe = {
            "feature": "CRITERIA",
            "provider": "OpenAI Compatible",
            "endpoint": first,
        }
        settings = {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "CRITERIA_PROVIDER": "OpenAI Compatible",
                "CRITERIA_COMPATIBLE_MODEL": "local:4b",
                "CRITERIA_COMPATIBLE_ALIAS": "Lab Ollama",
                "CRITERIA_COMPATIBLE_ENDPOINT": first,
            },
        }
        response = await browser.put(
            "/api/configuration",
            json={**settings, "compatibleKeys": {"CRITERIA": "private-test-key"}},
        )
        assert response.status_code == 200
        assert response.json()["compatibleKeys"] == {
            "CRITERIA": True,
            "ANALYSIS": False,
        }
        for public_response in (
            response,
            await browser.post("/api/configuration"),
            await browser.post("/api/settings"),
            await browser.get("/api/status"),
        ):
            assert "private-test-key" not in public_response.text
        assert (await browser.post(path, json=probe)).json() == {"models": ["local:4b"]}
        assert (
            await browser.post(path, json={**probe, "endpoint": second})
        ).status_code == 200
        settings["runtimeOverrides"]["CRITERIA_COMPATIBLE_ENDPOINT"] = second
        assert (
            await browser.put("/api/configuration", json=settings)
        ).status_code == 200
        assert (await browser.post(path, json=probe)).status_code == 200
        assert (
            await browser.post(
                path, json={**probe, "provider": "OpenAI", "apiKey": "unused"}
            )
        ).status_code == 200
        for invalid in [
            "file:///path",
            "http://user:pass@provider.test/v1",
            "https://api.openai.com/v1",
        ]:
            assert (
                await browser.post(path, json={**probe, "endpoint": invalid})
            ).status_code == 400
    assert seen == [
        (first + "/models", "Bearer private-test-key"),
        (second + "/models", "Bearer dummy"),
        (first + "/models", "Bearer dummy"),
        ("https://api.openai.com/v1/models", "Bearer official-only"),
    ]


@pytest.mark.anyio
@pytest.mark.parametrize("key", ["", "compatible-key"])
async def test_compatible_chat_never_sends_official_key(monkeypatch, key):
    from deciflow import ai_provider

    endpoint = "http://provider.test/v1"
    monkeypatch.setenv("OPENAI_API_KEY", "official-key")
    client = httpx.AsyncClient

    def respond(request):
        assert str(request.url) == endpoint + "/chat/completions"
        assert request.headers.get("Authorization") == (
            f"Bearer {key or ai_provider.DUMMY_API_KEY}"
        )
        assert json.loads(request.content)["response_format"]["type"] == "json_schema"
        return httpx.Response(
            200,
            json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]},
        )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: client(transport=httpx.MockTransport(respond), **kwargs),
    )
    config = ai_provider.configuration(
        "CRITERIA",
        {
            **ai_provider.DEFAULTS,
            "CRITERIA_PROVIDER": "OpenAI Compatible",
            "CRITERIA_COMPATIBLE_ALIAS": "Test API",
            "CRITERIA_COMPATIBLE_MODEL": "test",
            "CRITERIA_COMPATIBLE_ENDPOINT": endpoint,
        },
    )
    assert config["provider"] == "OpenAI Compatible"
    assert config["available"]
    text, metadata = await ai_provider.complete(
        config, "Instructions", "Data", 120, {"type": "object"}, key
    )
    assert text == "{}"
    assert metadata["provider"] == "OpenAI Compatible"


@pytest.mark.anyio
@pytest.mark.parametrize("reason", ["length", "error", ""])
async def test_incomplete_compatible_analysis_never_calls_openai(monkeypatch, reason):
    from deciflow import result_analysis

    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-key")
    save_settings(
        {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "ANALYSIS_PROVIDER": "OpenAI Compatible",
                "ANALYSIS_COMPATIBLE_MODEL": "local",
                "ANALYSIS_COMPATIBLE_ALIAS": "Ollama",
            },
        }
    )
    client = httpx.AsyncClient

    def respond(request):
        assert request.url.host == "host.docker.internal"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"finish_reason": reason, "message": {"content": "incomplete"}}
                ],
            },
        )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: client(transport=httpx.MockTransport(respond), **kwargs),
    )
    with pytest.raises(ValueError, match="no complete response"):
        await result_analysis.analyze_result({}, "en")
    with pytest.raises(ValueError, match="settings changed"):
        await result_analysis.analyze_result({}, "en", {"provider": "OpenAI"})
