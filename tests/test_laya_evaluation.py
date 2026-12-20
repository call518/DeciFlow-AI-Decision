"""Keep the live evaluation safe and honest about incorrect predictions."""

import json
from pathlib import Path

import httpx
import pytest
from conftest import DECISION_ANSWERS

from deciflow.classifier import Result
from deciflow.config import Engine
from deciflow.profiles import GENERAL_PROFILE_ID, get_profile
from scripts.evaluate_laya import (
    compare_criteria,
    comparison_profile,
    evaluate,
    summarize,
)


@pytest.mark.anyio
async def test_evaluation_refuses_paid_jev() -> None:
    with pytest.raises(ValueError, match="never calls paid Jev"):
        await evaluate(Engine("jev", "", "", "jev-1.13.0", 30), [])


@pytest.mark.anyio
async def test_evaluation_records_mismatches_and_provider_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def handle_request(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "routing": {"model": "english"},
                "usage": {"truncated": False},
                "answers": {
                    **DECISION_ANSWERS,
                    "category": {
                        "choice": "normal",
                        "confidence": 0.2,
                        "probabilities": {
                            "normal": 0.9,
                            "warning": 0.025,
                            "error": 0.025,
                            "security": 0.025,
                            "other": 0.025,
                        },
                    },
                },
            },
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handle_request))
    monkeypatch.setattr(httpx, "AsyncClient", lambda: client)
    rows = await evaluate(
        Engine("laya", "http://test/v1/systemone", "", "english", 120),
        [
            {"input": "routine operation", "expected": "normal"},
            {"input": "failed operation", "expected": "error"},
        ],
    )
    assert [row["correct"] for row in rows] == [True, False]
    assert rows[1]["result"]["decisions"]["category"]["choice"] == "normal"
    assert rows[1]["result"]["providerResponse"]["routing"]["model"] == "english"
    assert rows[1]["result"]["decisionAssessments"]["category"]["uncertain"] is False
    summary = summarize(rows)
    assert summary["certain"] == 2
    assert summary["certainCorrect"] == 1
    assert summary["confusionMatrix"]["error"]["normal"] == 1


def test_evaluation_separates_failures_and_uncertain_predictions() -> None:
    summary = summarize(
        [
            {
                "expected": "warning",
                "correct": False,
                "result": {
                    "error": "too long",
                    "providerResponse": {"usage": {"truncated": True}},
                },
            },
            {
                "expected": "error",
                "correct": True,
                "result": {
                    "decisions": {"category": {"choice": "error"}},
                    "decisionAssessments": {"category": {"uncertain": True}},
                },
            },
        ]
    )
    assert summary["failed"] == 1
    assert summary["truncated"] == 1
    assert summary["uncertain"] == 1
    assert summary["certain"] == 0
    assert summary["confusionMatrix"]["warning"]["failed"] == 1


@pytest.mark.anyio
async def test_compare_paired_criteria(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "criteria.json"
    original = get_profile(GENERAL_PROFILE_ID)
    path.write_text(json.dumps(original))
    before = comparison_profile(path)
    after = {**before, "instructions": "New rules"}

    async def classify(text: str, *args: object) -> Result:
        choice = "normal" if get_profile(GENERAL_PROFILE_ID) == before else "error"
        return {"decisions": {"category": {"choice": choice}}}

    monkeypatch.setattr("scripts.evaluate_laya.classify_log", classify)
    cases = [
        {"input": "one", "expected": "normal"},
        {"input": "two", "expected": "error"},
    ]
    result = await compare_criteria(
        Engine("laya", "http://test", "", "english", 30), cases, before, after
    )
    assert result["improved"] == [2] and result["regressed"] == [1]
    assert get_profile(GENERAL_PROFILE_ID) == original
    path.write_text(
        json.dumps(
            {
                **before,
                "questions": {"urgency": before["questions"]["urgency"]},
                "defaultDecision": "urgency",
            }
        )
    )
    with pytest.raises(ValueError, match="category"):
        comparison_profile(path)
