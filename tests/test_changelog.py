"""Verify changelog rendering and the command's output without writing Git state."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from scripts import generate_changelog

REPOSITORY = "owner/repo"
URL = f"https://github.com/{REPOSITORY}"
TAG_DATE = 1765411326


@pytest.fixture
def history(monkeypatch: pytest.MonkeyPatch):
    tags: list[str] = []
    logs: dict[str, list[tuple[int, str, str]]] = {}

    def git(*args: str) -> str:
        if args[0] == "for-each-ref":
            assert args[1:] == (
                "--format=%(refname:lstrip=2)%00%(creatordate:unix)",
                "refs/tags",
            )
            return "\n".join(f"{tag}\0{TAG_DATE}" for tag in tags)
        assert args[:5] == (
            "log",
            "--no-merges",
            "--topo-order",
            "--full-history",
            "--format=%H%x00%at%x00%s%x00",
        )
        assert args[-3:] == ("--", ".", ":(exclude)CHANGELOG.md")
        return "\n".join(
            f"{sha}\0{timestamp}\0{subject}\0"
            for timestamp, sha, subject in logs[args[-4]]
        )

    monkeypatch.setattr(generate_changelog, "git", git)
    return tags, logs


@pytest.mark.parametrize(
    "remote",
    [
        "git@github.com:owner/repo.git",
        "git@github.com:owner/repo",
        "https://github.com/owner/repo.git",
        "https://github.com/owner/repo/",
        "ssh://git@github.com/owner/repo.git",
    ],
)
def test_github_origin(monkeypatch: pytest.MonkeyPatch, remote: str) -> None:
    def git(*args: str) -> str:
        assert args == ("remote", "get-url", "origin")
        return remote

    monkeypatch.setattr(generate_changelog, "git", git)
    assert generate_changelog.github_repository() == REPOSITORY


def test_non_github_origin_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        generate_changelog,
        "git",
        lambda *args: "https://othergithub.com/owner/repo.git",
    )
    with pytest.raises(ValueError, match="not a GitHub repository"):
        generate_changelog.github_repository()


def test_tagged_ranges_and_commit_order(history) -> None:
    tags, logs = history
    tags.extend(["v0.10.0", "0.9.0", "0.10.0rc1"])
    logs.update(
        {
            "refs/tags/0.9.0": [(100, "a" * 40, "Initial")],
            "refs/tags/0.9.0..refs/tags/0.10.0rc1": [(300, "b" * 40, "Candidate")],
            "refs/tags/0.10.0rc1..refs/tags/v0.10.0": [
                (200, "c" * 40, "Older authored commit"),
                (400, "d" * 40, "Fix `hours_since_*` and <tag> [link]"),
            ],
        }
    )
    notes = generate_changelog.changelog(REPOSITORY)
    assert [line for line in notes.splitlines() if line.startswith("## ")] == [
        f"## [v0.10.0]({URL}/compare/0.10.0rc1...v0.10.0) - 2025-12-11",
        f"## [0.10.0rc1]({URL}/compare/0.9.0...0.10.0rc1) - 2025-12-11",
        f"## [0.9.0]({URL}/commits/0.9.0) - 2025-12-11",
    ]
    assert notes.index("Fix") < notes.index("Older authored commit")
    subject = r"Fix \`hours\_since\_\*\` and \<tag\> \[link\]"
    assert f"- {subject} ([ddddddd]({URL}/commit/{'d' * 40}))" in notes


def test_prerelease_order() -> None:
    expected = ["1.0.0a1", "1.0.0b1", "1.0.0rc2", "1.0.0rc10", "v1.0.0"]
    tags = ["v1.0.0", "1.0.0rc10", "1.0.0rc2", "1.0.0b1", "1.0.0a1"]
    assert sorted(tags, key=generate_changelog.version_key) == expected


def test_upcoming_tag_uses_untagged_commits(
    history, monkeypatch: pytest.MonkeyPatch
) -> None:
    tags, logs = history
    tags.append("v1.0.0rc1")
    logs["refs/tags/v1.0.0rc1"] = [(100, "a" * 40, "Tagged")]
    logs["refs/tags/v1.0.0rc1..HEAD"] = [(200, "b" * 40, "Upcoming")]

    class ReleaseDate(datetime):
        @classmethod
        def now(cls, tz=None):
            assert tz is UTC
            return cls(2025, 12, 12, tzinfo=tz)

    monkeypatch.setattr(generate_changelog, "datetime", ReleaseDate)
    notes = generate_changelog.changelog(REPOSITORY, "1.0.0")
    assert f"## [1.0.0]({URL}/compare/v1.0.0rc1...1.0.0) - 2025-12-12" in notes
    assert notes.index("Upcoming") < notes.index("Tagged")


def test_no_tags(history) -> None:
    assert "No release tags yet." in generate_changelog.changelog(REPOSITORY)
    with pytest.raises(ValueError, match="at least one existing release tag"):
        generate_changelog.changelog(REPOSITORY, "1.0.0")


@pytest.mark.parametrize("invalid", ["v2", "1.0.0-rc1", "1.0.0.post1"])
def test_invalid_release_tags_are_rejected(history, invalid: str) -> None:
    tags, _ = history
    tags.append(invalid)
    with pytest.raises(ValueError, match="Use a tag such as"):
        generate_changelog.changelog(REPOSITORY)


@pytest.mark.parametrize(
    ("upcoming", "message"),
    [
        ("v1.0.0", "must be higher"),
        ("0.9.0", "must be higher"),
        ("1.0.1", "No commits to release"),
        ("v2", "Use a tag such as"),
    ],
)
def test_invalid_upcoming_release(history, upcoming: str, message: str) -> None:
    tags, logs = history
    tags.append("1.0.0")
    logs["refs/tags/1.0.0..HEAD"] = []
    with pytest.raises(ValueError, match=message):
        generate_changelog.changelog(REPOSITORY, upcoming)


def test_main_writes_changelog(
    history, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(generate_changelog, "ROOT", tmp_path)
    monkeypatch.setattr(generate_changelog, "github_repository", lambda: REPOSITORY)
    monkeypatch.setattr(sys, "argv", ["generate_changelog.py"])
    generate_changelog.main()
    assert (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8") == (
        generate_changelog.changelog(REPOSITORY)
    )
