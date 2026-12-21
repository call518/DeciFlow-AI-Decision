"""Select complete new lines from a file tail only when a decision slot opens."""

import asyncio
import os
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import aclosing
from hashlib import sha256
from time import monotonic

import anyio
import asyncssh

from deciflow.chunks import source_records
from deciflow.classifier import EXECUTION_CONTROL, Result
from deciflow.sources import resolve_source

Read = Callable[[int, int], Awaitable[bytes]]


async def _tail(
    read: Read, start: int, end: int, limit: int
) -> list[tuple[int, int, str]]:
    """Read backwards in blocks, keeping byte boundaries and original order."""
    rows: list[tuple[int, int, str]] = []
    carry = b""
    boundary = None
    while end > start:
        pos = max(start, end - 65536)
        block = await read(pos, end - pos)
        if len(block) != end - pos:
            raise ValueError("Source changed while reading the latest chunk.")
        data = block + carry
        right = len(data)
        while True:
            sep = data.rfind(b"\n", 0, right)
            if sep < 0 and pos > start:
                carry = data[:right] if boundary is not None else b""
                break
            if boundary is not None:
                text = data[sep + 1 : right].decode("utf-8").strip()
                if text:
                    rows.append((pos + sep + 1, boundary, text))
                    if len(rows) == limit:
                        return rows[::-1]
            if sep < 0:
                break
            boundary = pos + sep + 1
            right = sep
        end = pos
    return rows[::-1]


class LatestFile:
    """Own one physical file's cursor and idle timer, never a queued chunk."""

    def __init__(self, source: str, spec: Result, from_start: bool):
        self.source = source
        self.spec = spec
        self.control = EXECUTION_CONTROL.get()
        self.cursor = self.control.cursors.get(source) if self.control else None
        self.restoring = bool(self.cursor)
        self.from_start = from_start or bool(self.control and self.control.recovering)
        self.last_end = -1
        self.changed = 0.0

    async def select(
        self, read: Read, size: int, identity: tuple[int, int] | None = None
    ) -> Result | None:
        old = self.cursor
        prefix = await read(0, min(size, 256)) if size else b""
        device, inode = identity or (None, None)
        changed = old and (
            size < old["offset"]
            or old["device"] != device
            or old["inode"] != inode
            or sha256(prefix[: old["prefixBytes"]]).hexdigest() != old["prefix"]
        )
        if changed and self.restoring:
            raise ValueError(
                "Source changed since checkpoint; automatic recovery was stopped."
            )
        self.restoring = False
        if not old or changed:
            offset = 0 if changed or self.from_start else size
            partial_start = bool(offset and await read(offset - 1, 1) != b"\n")
            old = {
                "partialStart": partial_start,
                "offset": offset,
                "line": 0,
                "device": device,
                "inode": inode,
                "prefix": sha256(prefix).hexdigest(),
                "prefixBytes": len(prefix),
            }
            self.cursor = old
            self.last_end = -1
            if self.control and self.control.checkpoint:
                await self.control.checkpoint(self.source, old)
        start = old["offset"]
        if size <= start:
            return None
        limit = self.spec["chunkEvents"]
        # One extra complete event distinguishes a skipped range from leading blanks.
        rows = await _tail(read, start, size, limit + 1)
        if old.get("partialStart") and rows and rows[0][0] == start:
            rows.pop(0)
        if not rows:
            return None
        if rows[-1][1] != self.last_end:
            self.last_end = rows[-1][1]
            self.changed = monotonic()
        if len(rows) < limit and monotonic() - self.changed < 1:
            return None
        skipped = rows[1][0] - start if len(rows) > limit else 0
        rows = rows[-limit:]
        first = old["line"] + 1
        cursor = {
            **old,
            "partialStart": False,
            "offset": rows[-1][1],
            "line": old["line"] + len(rows),
            "prefix": sha256(prefix).hexdigest(),
            "prefixBytes": len(prefix),
        }

        async def lines() -> AsyncGenerator[Result, None]:
            for number, (_, _, text) in enumerate(rows, first):
                yield {"source": self.source, "line": number, "input": text}

        async with aclosing(source_records(lines(), self.spec)) as records:
            record = await anext(records)
        if self.control and not self.control.ready.is_set():
            return None
        self.cursor = cursor
        return {
            **record,
            "skippedBytes": skipped,
            "advancedBytes": cursor["offset"] - start,
            "_checkpoint": cursor,
        }


async def follow_latest(
    path: str,
    spec: Result,
    source: str,
    from_start: bool,
    removed: asyncio.Event | None,
    sftp: asyncssh.SFTPClient | None = None,
    changed: asyncio.Event | None = None,
) -> AsyncGenerator[Result, None]:
    """Pass a deferred read through the existing fair file and host mergers."""
    state = LatestFile(source, spec, from_start)

    async def select() -> Result | None:
        try:
            if sftp:
                async with sftp.open(path, "rb", encoding=None) as remote:
                    size = (await remote.stat()).size
                    if size is None:
                        raise ValueError("Remote file size is unavailable.")

                    async def read(offset: int, length: int) -> bytes:
                        return await remote.read(length, offset=offset)

                    return await state.select(read, size)
            resolve_source(path, follow=True)
            async with await anyio.open_file(path, "rb") as local:
                stat = os.fstat(local.wrapped.fileno())

                async def read_local(offset: int, length: int) -> bytes:
                    await local.seek(offset)
                    return await local.read(length)

                return await state.select(
                    read_local, stat.st_size, (stat.st_dev, stat.st_ino)
                )
        except (FileNotFoundError, asyncssh.SFTPNoSuchFile):
            state.from_start = True
            return None

    # Establish the initial EOF before other files can consume the first slot.
    if not from_start and not state.cursor and not state.from_start:
        await select()
    failure = None
    selected = False

    async def fetch() -> Result | None:
        nonlocal failure, selected
        try:
            result = await select()
            selected = result is not None
            return result
        except (asyncssh.Error, OSError, ValueError) as exc:
            failure = exc
            return None

    while not (removed and removed.is_set()):
        yield {"_selectLatest": fetch}
        if failure is not None:
            raise failure
        if not selected:
            if changed is None:
                await asyncio.sleep(0.25)
            else:
                await changed.wait()
                changed.clear()


async def select_latest(
    records: AsyncGenerator[Result, None],
) -> AsyncGenerator[Result, None]:
    """Resolve only the winning reader, after downstream backpressure and pause."""
    control = EXECUTION_CONTROL.get()
    sequences: dict[tuple[str, str], int] = {}
    async with aclosing(records):
        async for item in records:
            select = item.pop("_selectLatest", None)
            if not select:
                yield item
                continue
            if control:
                await control.ready.wait()
            record = await select()
            if record:
                if "hostId" in item:
                    key = (item["hostId"], item["sourceId"])
                    sequences[key] = sequences.get(key, 0) + 1
                    item["chunkSequence"] = sequences[key]
                yield {**item, **record}
