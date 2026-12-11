"""Write CHANGELOG.md from local Git release tags.

Run python scripts/generate_changelog.py [VERSION] from the checkout.
Pass VERSION to include a section for that upcoming tag before creating it.
"""

import argparse
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from scripts.check_release import release_version

MARKDOWN_SPECIAL = re.compile(r"([\\`*_\[\]<>])")
GITHUB_REMOTE = re.compile(
    r"(?:https://github\.com/|ssh://git@github\.com/|git@github\.com:)"
    r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?"
)
PRERELEASE_ORDER = {"a": 0, "b": 1, "rc": 2}


def git(*args: str) -> str:
    """Read Git metadata from the project checkout."""
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.strip()


def github_repository() -> str:
    """Return the GitHub owner and repository used in changelog links."""
    match = GITHUB_REMOTE.fullmatch(git("remote", "get-url", "origin"))
    if not match:
        raise ValueError("The origin remote is not a GitHub repository.")
    return match.group(1)


def version_key(tag: str) -> tuple[int, ...]:
    """Validate the tag and sort alpha, beta, release candidate, then final."""
    base, *prerelease = re.split(r"(a|b|rc)", release_version(tag))
    version = tuple(map(int, base.split(".")))
    if prerelease:
        phase, number = prerelease
        return (*version, PRERELEASE_ORDER[phase], int(number))
    return (*version, len(PRERELEASE_ORDER), 0)


def commit_lines(repository: str, revision: str) -> list[str]:
    """List non-merge commits by UTC author time, excluding changelog-only edits."""
    parts = git(
        "log",
        "--no-merges",
        "--topo-order",
        "--full-history",
        "--format=%H%x00%at%x00%s%x00",
        revision,
        "--",
        ".",
        ":(exclude)CHANGELOG.md",
    ).split("\0")
    commits = [
        (int(timestamp), sha.strip(), MARKDOWN_SPECIAL.sub(r"\\\1", subject.strip()))
        for sha, timestamp, subject in zip(parts[::3], parts[1::3], parts[2::3])
    ]
    commits.sort(key=lambda commit: commit[0], reverse=True)
    return [
        f"- {subject} ([{sha[:7]}](https://github.com/{repository}/commit/{sha}))"
        for _, sha, subject in commits
    ]


def changelog(repository: str, upcoming: str | None = None) -> str:
    """Render tagged releases and optionally the next version's untagged commits."""
    url = f"https://github.com/{repository}"
    tags = [
        line.split("\0")
        for line in git(
            "for-each-ref",
            "--format=%(refname:lstrip=2)%00%(creatordate:unix)",
            "refs/tags",
        ).splitlines()
    ]
    tags.sort(key=lambda entry: version_key(entry[0]))
    sections = []
    if upcoming is not None:
        upcoming_key = version_key(upcoming)
        if not tags:
            raise ValueError("A new version needs at least one existing release tag.")
        latest = tags[-1][0]
        if upcoming_key <= version_key(latest):
            raise ValueError(
                f"Version {upcoming} must be higher than the latest tag {latest}."
            )
        lines = commit_lines(repository, f"refs/tags/{latest}..HEAD")
        if not lines:
            raise ValueError(f"No commits to release since {latest}.")
        date = datetime.now(UTC).date()
        sections.append(
            (f"## [{upcoming}]({url}/compare/{latest}...{upcoming}) - {date}", lines)
        )

    for index in reversed(range(len(tags))):
        tag, timestamp = tags[index]
        date = datetime.fromtimestamp(int(timestamp), UTC).date()
        revision = f"refs/tags/{tag}"
        link = f"{url}/commits/{tag}"
        if index:
            previous = tags[index - 1][0]
            link = f"{url}/compare/{previous}...{tag}"
            revision = f"refs/tags/{previous}..{revision}"
        sections.append(
            (f"## [{tag}]({link}) - {date}", commit_lines(repository, revision))
        )

    notes = [
        "# Changelog",
        "",
        "Generated from Git history by `python scripts/generate_changelog.py`.",
        "Release dates use UTC. Each release lists non-merge commits that changed",
        "files other than CHANGELOG.md, ordered by UTC author time, newest first.",
        "",
    ]
    if not sections:
        notes.extend(["No release tags yet.", ""])
    for heading, lines in sections:
        notes.extend([heading, "", *lines, ""])
    return "\n".join(notes).rstrip("\n") + "\n"


def main() -> None:
    """Write CHANGELOG.md at the repository root."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "version", nargs="?", help="version tag to include before tagging"
    )
    args = parser.parse_args()
    output = ROOT / "CHANGELOG.md"
    try:
        output.write_text(
            changelog(github_repository(), args.version), encoding="utf-8"
        )
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"Git command failed: {error.stderr or error}\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Changelog generation failed: {error}\n")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
