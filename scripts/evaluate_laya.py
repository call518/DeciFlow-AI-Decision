"""Evaluate the configured Laya request against labeled, non-sensitive samples."""

import argparse
import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

from deciflow.classifier import DecisionError, Result, classify_log
from deciflow.config import Engine, get_engine
from deciflow.paths import resolve_env_path
from deciflow.profiles import (
    GENERAL_PROFILE_ID,
    PROFILES,
    use_profile_snapshot,
    validate_profiles,
)

ROOT = Path(__file__).resolve().parents[1]


async def evaluate(engine: Engine, cases: list[dict[str, str]]) -> list[Result]:
    """Compare actual predictions with expected labels; never call paid Jev."""
    if engine.name != "laya":
        raise ValueError("This evaluation requires Laya; it never calls paid Jev.")
    semaphore = asyncio.Semaphore(min(engine.concurrency, 2))
    async with httpx.AsyncClient() as client:

        async def handle_case(case: dict[str, str]) -> Result:
            async with semaphore:
                try:
                    result = await classify_log(
                        case["input"],
                        engine,
                        client,
                        case.get("profile", GENERAL_PROFILE_ID),
                    )
                except DecisionError as error:
                    result = {**error.metadata, "error": str(error)}
            return {
                **case,
                "correct": result.get("decisions", {}).get("category", {}).get("choice")
                == case["expected"],
                "result": result,
            }

        return await asyncio.gather(*(handle_case(case) for case in cases))


def summarize(rows: list[Result]) -> Result:
    """Count mismatches and failures without treating confidence as accuracy."""
    categories = list(PROFILES[GENERAL_PROFILE_ID]["questions"]["category"]["criteria"])
    matrix = {key: dict.fromkeys([*categories, "failed"], 0) for key in categories}
    truncated = uncertain = failures = correct = certain = certain_correct = 0
    for row in rows:
        result = row["result"]
        failed = "error" in result
        predicted = "failed" if failed else result["decisions"]["category"]["choice"]
        matrix[row["expected"]][predicted] += 1
        failures += failed
        provider = result.get("providerResponse")
        usage = provider.get("usage") if isinstance(provider, dict) else None
        truncated += isinstance(usage, dict) and usage.get("truncated") is True
        correct += row["correct"]
        assessment = result.get("decisionAssessments", {}).get("category", {})
        uncertain += assessment.get("uncertain") is True
        if not failed and assessment.get("uncertain") is False:
            certain += 1
            certain_correct += row["correct"]
    return {
        "total": len(rows),
        "correct": correct,
        "failed": failures,
        "truncated": truncated,
        "uncertain": uncertain,
        "certain": certain,
        "certainCorrect": certain_correct,
        "confusionMatrix": matrix,
    }


def comparison_profile(path: Path) -> Result:
    """Read one Criteria definition in bundled JSON format without mutating the registry."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    profile = validate_profiles({GENERAL_PROFILE_ID: raw})[GENERAL_PROFILE_ID]
    category = profile["questions"].get("category", {})
    options = PROFILES[GENERAL_PROFILE_ID]["questions"]["category"]["criteria"]
    if category.get("type") != "choice" or set(category["criteria"]) != set(options):
        raise ValueError("Comparison requires the five standard category choices.")
    return profile


async def compare_criteria(
    engine: Engine, cases: list[dict[str, str]], before: Result, after: Result
) -> Result:
    """Compare ordered pairs on identical inputs using one model and no Actions."""
    samples = [{"input": case["input"], "expected": case["expected"]} for case in cases]
    reports = []
    for profile in (before, after):
        with use_profile_snapshot({GENERAL_PROFILE_ID: profile}):
            rows = await evaluate(engine, samples)
        reports.append({"criteria": profile, **summarize(rows), "rows": rows})
    baseline, candidate = reports
    pairs = list(zip(baseline["rows"], candidate["rows"], strict=True))
    return {
        "model": engine.model,
        "before": baseline,
        "after": candidate,
        "improved": [
            i for i, (a, b) in enumerate(pairs, 1) if not a["correct"] and b["correct"]
        ],
        "regressed": [
            i for i, (a, b) in enumerate(pairs, 1) if a["correct"] and not b["correct"]
        ],
    }


def main() -> None:
    """Write a live evaluation report without modifying application settings."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare-criteria",
        nargs=2,
        type=Path,
        metavar=("BEFORE", "AFTER"),
        help="Evaluate two Criteria JSON files on the same cases, overriding case profiles.",
    )
    parser.add_argument(
        "--model",
        action="append",
    )
    parser.add_argument(
        "--cases", type=Path, default=ROOT / "tests/fixtures/log_evaluation.json"
    )
    parser.add_argument(
        "--output", type=Path, default=Path("/tmp/laya-validation.json")
    )
    args = parser.parse_args()
    load_dotenv(resolve_env_path())
    engine = get_engine()
    if engine.name != "laya":
        parser.error(
            "Select Laya in Configurations (or .env without a UI override); this script never calls paid Jev."
        )
    cases = json.loads(args.cases.read_text())
    if not cases or any(
        not isinstance(case, dict)
        or not isinstance(case.get("input"), str)
        or case.get("expected")
        not in PROFILES[GENERAL_PROFILE_ID]["questions"]["category"]["criteria"]
        or case.get("profile", GENERAL_PROFILE_ID) not in PROFILES
        for case in cases
    ):
        parser.error("Cases require log text, a valid expected category and profile.")
    profiles = None
    if args.compare_criteria:
        try:
            profiles = [comparison_profile(path) for path in args.compare_criteria]
        except (OSError, ValueError, TypeError) as error:
            parser.error(str(error))
    reports = []
    for model in args.model or [engine.model]:
        selected = replace(engine, model=model)
        _ = selected.head_tokens
        if profiles:
            comparison = asyncio.run(
                compare_criteria(selected, cases, profiles[0], profiles[1])
            )
            reports.append(comparison)
            print(
                f"{model}: {comparison['before']['correct']} → {comparison['after']['correct']} of {len(cases)} matched"
            )
            continue
        rows = asyncio.run(evaluate(selected, cases))
        correct = sum(row["correct"] for row in rows)
        reports.append({"model": model, **summarize(rows), "rows": rows})
        print(f"{model}: {correct}/{len(rows)} expected labels matched")
    args.output.write_text(
        json.dumps(
            {"evaluatedAt": datetime.now(UTC).isoformat(), "reports": reports}, indent=2
        )
    )
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
