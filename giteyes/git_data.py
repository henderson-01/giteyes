"""Reads data out of a git repository.

Functions take a `git.Repo` and return plain data (dicts, lists, `models`
dataclasses) with no UI code, so they are easy to unit test against a
throwaway repo.
"""

from __future__ import annotations

import os
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from git import InvalidGitRepositoryError, NoSuchPathError, Repo

from .models import CommitInfo, ContributorInfo, FileChurn


class NotAGitRepoError(Exception):
    """Raised when the given path is not inside a git repository."""


class PartialCloneError(Exception):
    """Raised for partial clones, which fetch missing data from the network."""


def _is_partial_clone(repo: Repo) -> bool:
    with repo.config_reader() as reader:
        return any(
            section.startswith("remote ")
            and (reader.has_option(section, "promisor") or reader.has_option(section, "partialclonefilter"))
            for section in reader.sections()
        )


def get_repo(path: Path | str) -> Repo:
    """Open the git repository containing `path`."""
    try:
        repo = Repo(Path(path), search_parent_directories=True)
    except (InvalidGitRepositoryError, NoSuchPathError) as exc:
        raise NotAGitRepoError(f"{path} is not a git repository") from exc
    if _is_partial_clone(repo):
        raise PartialCloneError(
            f"{path} is a partial clone. giteyes needs a full clone, because Git would "
            "fetch missing data from the remote. Clone the repository without --filter."
        )
    return repo


def _local_cutoff(weeks: int, now: datetime) -> datetime:
    """Return the local time `weeks` before `now`, with the UTC offset in effect on that date."""
    return (now - timedelta(weeks=weeks)).astimezone()


def get_commit_heatmap(repo: Repo, weeks: int = 13) -> dict[date, int]:
    """Count commits per calendar day over the last `weeks` weeks."""
    since = _local_cutoff(weeks, datetime.now())
    counts: dict[date, int] = defaultdict(int)
    for commit in repo.iter_commits(since=since.isoformat()):
        counts[commit.committed_datetime.date()] += 1
    return dict(counts)


def build_heatmap_grid(counts: dict[date, int], weeks: int = 13) -> list[list[int]]:
    """Turn a date-to-count mapping into a `weeks` x 7 grid, Monday through Sunday."""
    today = datetime.now().astimezone().date()
    start = today - timedelta(days=today.weekday())  # most recent Monday
    grid: list[list[int]] = []
    for week_index in range(weeks - 1, -1, -1):
        week_start = start - timedelta(weeks=week_index)
        week = [counts.get(week_start + timedelta(days=day), 0) for day in range(7)]
        grid.append(week)
    return grid


def _first_line(message: str | bytes | None) -> str:
    """Return the first non-empty line of a commit message, or ""."""
    if isinstance(message, bytes):
        message = message.decode("utf-8", errors="replace")
    stripped = (message or "").strip()
    return stripped.splitlines()[0] if stripped else ""


def get_recent_commits(repo: Repo, limit: int = 12) -> list[CommitInfo]:
    """Return the `limit` most recent commits, newest first."""
    commits = []
    for commit in repo.iter_commits(max_count=limit):
        stats = commit.stats.total
        commits.append(
            CommitInfo(
                hexsha=commit.hexsha,
                message=_first_line(commit.message),
                author=commit.author.name
                if (commit.author and commit.author.name)
                else "unknown",
                committed_at=commit.committed_datetime,
                insertions=stats.get("insertions", 0),
                deletions=stats.get("deletions", 0),
            )
        )
    return commits


def get_contributors(
    repo: Repo, limit: int | None = None, max_commits: int = 1000
) -> list[ContributorInfo]:
    """Rank contributors by commit count over the last `max_commits` commits."""
    counter: Counter[tuple[str, str]] = Counter()
    for commit in repo.iter_commits(max_count=max_commits):
        key = (
            commit.author.name if (commit.author and commit.author.name) else "unknown",
            commit.author.email
            if (commit.author and commit.author.name)
            else "unknown",
        )
        counter[key] += 1

    ranked = [
        ContributorInfo(name=name, email=email, commit_count=count)
        for (name, email), count in counter.most_common(limit)
    ]
    return ranked


def get_churn_hotspots(
    repo: Repo, limit: int = 6, max_commits: int = 200
) -> list[FileChurn]:
    """Rank files by total lines changed over the last `max_commits` commits."""
    changes: Counter[str] = Counter()
    touches: Counter[str] = Counter()
    for commit in repo.iter_commits(max_count=max_commits):
        for path, stat in commit.stats.files.items():
            string_path = path if isinstance(path, str) else os.fspath(path)
            changes[string_path] += stat.get("lines", 0)
            touches[string_path] += 1

    hotspots = [
        FileChurn(path=path, changes=count, commit_count=touches[path])
        for path, count in changes.most_common(limit)
    ]
    return hotspots


def get_hotspots_for_commit(
    repo: Repo, commit_hash: str, limit: int = 6
) -> list[FileChurn]:
    """Rank files by total lines changed in a single commit."""
    commit = repo.commit(commit_hash)

    hotspots = []
    for path, stat in commit.stats.files.items():
        string_path = path if isinstance(path, str) else os.fspath(path)
        total_changes = stat.get(
            "lines", stat.get("insertions", 0) + stat.get("deletions", 0)
        )
        hotspots.append(
            FileChurn(path=string_path, changes=total_changes, commit_count=1)
        )

    hotspots.sort(key=lambda h: h.changes, reverse=True)
    return hotspots[:limit]
