"""Exercise latest-only byte ranges without making provider requests."""

import pytest

from deciflow.latest import LatestFile, _tail

pytestmark = pytest.mark.anyio


async def test_latest_reverse_read_and_utf8_boundaries() -> None:
    data = b"old\n" * 500000 + "끝\n".encode() + b"\nnew\npartial"
    fetched = 0

    async def read(start: int, length: int) -> bytes:
        nonlocal fetched
        fetched += length
        return data[start : start + length]

    assert [r[2] for r in await _tail(read, 0, len(data), 2)] == ["끝", "new"]
    assert fetched == 65536
    data = "가\n".encode() + b"x" * 65535 + b"\n" + b"y" * 70000
    assert [r[2] for r in await _tail(read, 0, len(data), 2)] == ["가", "x" * 65535]


async def test_latest_jsonl_new_only() -> None:
    data = b"partial"

    async def read(start: int, length: int) -> bytes:
        return data[start : start + length]

    state = LatestFile(
        "test",
        {
            "chunkEvents": 1,
            "format": "jsonl",
            "contentField": "message",
            "profile": "test",
        },
        False,
    )
    assert await state.select(read, len(data)) is None
    data += b' end\n{"message":"one"}\n{"message":"two"}\n'
    row = await state.select(read, len(data))
    assert row and row["input"] == "two"
    assert row["skippedBytes"] == len(b' end\n{"message":"one"}\n')
    assert row["advancedBytes"] == len(data) - len(b"partial")
    assert await state.select(read, len(data)) is None
    data += b"invalid\n"
    row = await state.select(read, len(data))
    assert row and row["error"]
    assert row["advancedBytes"] == len(b"invalid\n")
