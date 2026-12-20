"""Evaluate the configured Laya request against labeled, non-sensitive samples."""

import argparse
import asyncio
import json
from collections.abc import AsyncGenerator
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime
from math import ceil
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import httpx
from dotenv import load_dotenv

from deciflow.classifier import DecisionError, Result, classify_log, classify_stream
from deciflow.config import Engine, get_engine
from deciflow.paths import resolve_env_path
from deciflow.profiles import (
    GENERAL_PROFILE_ID,
    PROFILES,
    use_profile_snapshot,
    validate_profiles,
)
from deciflow.result_store import SQLiteResultStore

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


def distribution(samples: list[float]) -> Result | None:
    """Return median and nearest-rank P95 in milliseconds when samples exist."""
    if not samples:
        return None
    return {
        "medianMs": median(samples),
        "p95Ms": sorted(samples)[ceil(len(samples) * 0.95) - 1],
    }


async def benchmark(
    engine: Engine, cases: list[dict[str, str]], delay_ms: int
) -> Result:
    """Time the first case separately, then stream the rest to temporary SQLite."""
    if engine.name != "laya":
        raise ValueError("Benchmark requires Laya.")
    if len(cases) < 2 or delay_ms < 0:
        raise ValueError("Use at least two cases and a nonnegative Action delay.")
    concurrency = min(engine.concurrency, 2)
    snapshot = {
        "jobId": "benchmark",
        "startedAt": datetime.now(UTC).isoformat(),
        "settings": {"mode": "batch"},
        "state": "running",
    }
    async with httpx.AsyncClient(timeout=engine.timeout) as client:

        async def classify(record: Result) -> Result:
            return await classify_log(
                record["input"], engine, client, record["profile"]
            )

        async def general(text: str) -> Result:
            return await classify_log(text, engine, client)

        async def records(batch: list[dict[str, str]]) -> AsyncGenerator[Result, None]:
            for case in batch:
                yield {
                    "input": case["input"],
                    "profile": case.get("profile", GENERAL_PROFILE_ID),
                    "started": perf_counter(),
                }

        async def measure(batch: list[dict[str, str]]) -> Result:
            classification = []
            delivery = []
            actions = []
            errors = []
            start = perf_counter()
            async for index, result in classify_stream(
                records(batch), general, concurrency, classify_record=classify
            ):
                admitted = result.pop("started")
                classification.append(result["elapsedMs"])
                if result.get("error"):
                    errors.append({"index": index, "error": result["error"]})
                elif delay_ms:
                    action_start = perf_counter()
                    await asyncio.sleep(delay_ms / 1000)
                    actions.append((perf_counter() - action_start) * 1000)
                await asyncio.to_thread(
                    store.append,
                    "benchmark",
                    {"type": "result", "index": index, "result": result},
                    snapshot,
                )
                delivery.append((perf_counter() - admitted) * 1000)
            elapsed = perf_counter() - start
            return {
                "total": len(batch),
                "failed": len(errors),
                "errors": errors,
                "wallMs": elapsed * 1000,
                "successfulPerSecond": (len(batch) - len(errors)) / elapsed,
                "classification": distribution(classification),
                "simulatedAction": distribution(actions),
                "throughCommit": distribution(delivery),
            }

        with (
            TemporaryDirectory() as root,
            closing(SQLiteResultStore(Path(root) / "benchmark.db")) as store,
        ):
            store.create("benchmark", snapshot)
            first = await measure(cases[:1])
            subsequent = await measure(cases[1:])
    return {
        "model": engine.model,
        "concurrency": concurrency,
        "actionDelayMs": delay_ms,
        "inputBytes": [len(case["input"].encode()) for case in cases],
        "questionCounts": [
            len(PROFILES[case.get("profile", GENERAL_PROFILE_ID)]["questions"])
            for case in cases
        ],
        "first": first,
        "subsequent": subsequent,
    }


def main() -> None:
    """Write a live evaluation report without modifying application settings."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--benchmark",
        type=int,
        metavar="ACTION_MS",
        help="Compare no Action with a positive simulated delay in milliseconds (two passes).",
    )
    modes.add_argument(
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
    if args.benchmark is not None and (args.benchmark <= 0 or len(cases) < 2):
        parser.error(
            "Benchmark requires a positive Action delay and at least two cases."
        )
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
        if args.benchmark is not None:
            for delay in (0, args.benchmark):
                timing = asyncio.run(benchmark(selected, cases, delay))
                reports.append(timing)
                print(
                    f"{model} ({delay} ms): {timing['subsequent']['successfulPerSecond']:.2f} successful/s after first"
                )
            continue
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
