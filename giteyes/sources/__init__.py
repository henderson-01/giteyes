"""Data source abstraction.

The dashboard doesn't care where its data comes from; it just needs something
that can answer these questions. `LocalGitSource` is the current implementation.
"""

from __future__ import annotations

from typing import Protocol

from ..models import CommitInfo, ContributorInfo, FileChurn


class DataSource(Protocol):
    """Anything that can supply the dashboard's four panels of data."""

    @property
    def label(self) -> str: ...

    def get_hotspots_for_commit(self, commit_hash: str) -> list[FileChurn]: ...

    def get_heatmap_grid(self, weeks: int) -> list[list[int]]: ...

    def get_recent_commits(self, limit: int) -> list[CommitInfo]: ...

    def get_contributors(self, limit: int) -> list[ContributorInfo]: ...

    def get_churn_hotspots(self, limit: int) -> list[FileChurn]: ...
