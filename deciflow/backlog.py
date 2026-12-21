"""Measure Realtime backlog on demand from durable reader positions."""

import os
import stat
from hashlib import sha256

import anyio
import asyncssh

from deciflow.classifier import Result
from deciflow.source_registry import source_pattern
from deciflow.ssh_hosts import ssh_connection_options


def _local_size(source: str, cursor: Result) -> int | None:
    attrs = os.stat(source)
    if (
        not stat.S_ISREG(attrs.st_mode)
        or attrs.st_dev != cursor.get("device")
        or attrs.st_ino != cursor.get("inode")
    ):
        return None
    with open(
        source, "rb", opener=lambda path, flags: os.open(path, flags | os.O_NONBLOCK)
    ) as file:
        opened = os.fstat(file.fileno())
        if (opened.st_dev, opened.st_ino) != (attrs.st_dev, attrs.st_ino):
            return None
        prefix = file.read(cursor["prefixBytes"])
    return opened.st_size if sha256(prefix).hexdigest() == cursor["prefix"] else None


async def measure_backlog(
    positions: dict[str, Result], specs: list[Result]
) -> list[Result]:
    """Check tracked files once and report sizes or an explicit failure reason."""
    rows: dict[str, Result] = {}
    remote: dict[str, list[str]] = {}
    hosts = {
        source_pattern({**spec, "path": ""}): spec
        for spec in specs
        if spec.get("type") == "ssh"
    }
    for source, cursor in positions.items():
        rows[source] = {"source": source, "bytes": None}
        row = rows[source]
        if not cursor.get("generation") or cursor["completedOffset"] is None:
            row["reason"] = "position"
        elif source.startswith("ssh://"):
            host = next((key for key in hosts if source.startswith(key + "/")), None)
            if host is None:
                row["reason"] = "unreachable"
            else:
                remote.setdefault(host, []).append(source)
        else:
            try:
                size = await anyio.to_thread.run_sync(
                    _local_size, source, cursor, abandon_on_cancel=True
                )
                _set_size(row, cursor, size)
            except OSError:
                row["reason"] = "unreachable"

    async def check_host(host: str, sources: list[str]) -> None:
        spec = hosts[host]
        try:
            with anyio.fail_after(15):
                async with (
                    asyncssh.connect(
                        spec["host"], **ssh_connection_options(spec)
                    ) as connection,
                    connection.start_sftp_client() as sftp,
                ):
                    for source in sources:
                        cursor = positions[source]
                        try:
                            async with sftp.open(
                                source[len(host) :], "rb", encoding=None
                            ) as file:
                                size = (await file.stat()).size
                                prefix = await file.read(
                                    cursor["prefixBytes"], offset=0
                                )
                            if sha256(prefix).hexdigest() != cursor["prefix"]:
                                size = None
                            _set_size(rows[source], cursor, size)
                        except (asyncssh.Error, OSError):
                            rows[source]["reason"] = "unreachable"
        except (asyncssh.Error, OSError, TimeoutError, ValueError):
            for source in sources:
                if rows[source]["bytes"] is None:
                    rows[source].setdefault("reason", "unreachable")

    async with anyio.create_task_group() as group:
        for host, sources in remote.items():
            group.start_soon(check_host, host, sources)
    return [rows[source] for source in sorted(rows)]


def _set_size(row: Result, cursor: Result, size: int | None) -> None:
    if size is None or size < cursor["offset"]:
        row["reason"] = "changed"
    else:
        row["bytes"] = size - cursor["completedOffset"]
