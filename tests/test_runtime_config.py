"""Verify safe runtime settings, atomic saves, and per-execution isolation."""

import asyncio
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
        {"CRITERIA_OPENAI_MODEL": ""},
        {"ANALYSIS_PROVIDER": "Ollama"},
        {"ANALYSIS_TIMEOUT": "0"},
        {"CRITERIA_OLLAMA_ENDPOINT": "http://example.com"},
        {"CRITERIA_PROVIDER": "Ollama", "CRITERIA_OLLAMA_MODEL": "example:4b-cloud"},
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
async def test_probe_restricts_destination_and_filters_cloud_models(monkeypatch):
    from deciflow import ai_provider

    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-key")
    client = httpx.AsyncClient
    seen = []

    def respond(request):
        seen.append(str(request.url))
        if request.url.host == "api.openai.com":
            assert request.headers["Authorization"] == "Bearer synthetic-key"
            return httpx.Response(200, json={"data": []})
        assert "authorization" not in request.headers
        return httpx.Response(
            200,
            json={
                "models": [
                    {"name": "a-cloud"},
                    {"name": "alias", "remote_model": "remote"},
                    {"name": "local:4b"},
                ]
            },
        )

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
        for endpoint in [
            "http://127.0.0.1:11434/path",
            "http://localhost:80",
            "https://other.invalid",
        ]:
            assert (
                await browser.post(
                    path, json={"provider": "Ollama", "endpoint": endpoint}
                )
            ).status_code == 400
        assert not seen
        endpoint = ai_provider.LOCAL_ENDPOINTS[0]
        response = await browser.post(
            path, json={"provider": "Ollama", "endpoint": endpoint}
        )
        assert response.json() == {"models": ["local:4b"]}
        assert (
            await browser.post(path, json={"provider": "OpenAI", "endpoint": endpoint})
        ).status_code == 200
        assert seen == [endpoint + "/api/tags", "https://api.openai.com/v1/models"]


@pytest.mark.anyio
@pytest.mark.parametrize("reason", ["length", "error", ""])
async def test_incomplete_ollama_analysis_never_calls_openai(monkeypatch, reason):
    from deciflow import result_analysis

    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-key")
    save_settings(
        {
            "resultsPerPage": 30,
            "runtimeOverrides": {
                "ANALYSIS_PROVIDER": "Ollama",
                "ANALYSIS_OLLAMA_MODEL": "local",
            },
        }
    )
    client = httpx.AsyncClient

    def respond(request):
        assert request.url.host == "127.0.0.1"
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "local"}]})
        return httpx.Response(
            200,
            json={
                "done": True,
                "done_reason": reason,
                "message": {"content": "incomplete"},
            },
        )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kwargs: client(transport=httpx.MockTransport(respond), **kwargs),
    )
    with pytest.raises(ValueError, match="did not complete"):
        await result_analysis.analyze_result({}, "en")
    with pytest.raises(ValueError, match="settings changed"):
        await result_analysis.analyze_result({}, "en", {"provider": "OpenAI"})
