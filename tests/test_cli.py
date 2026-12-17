from __future__ import annotations

from git import Repo
from typer.testing import CliRunner

from giteyes.cli import app

runner = CliRunner()


def test_version_flag_prints_version_and_exits():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "giteyes" in result.stdout


def test_rejects_non_git_directory(tmp_path):
    result = runner.invoke(app, [str(tmp_path)])
    assert result.exit_code == 1
    assert "not a git repository" in result.stdout


def test_partial_clone_is_reported_as_error(git_repo):
    Repo(git_repo).git.config("remote.origin.promisor", "true")
    result = runner.invoke(app, [str(git_repo)])
    assert result.exit_code == 1
    assert "partial clone" in result.stdout


def test_missing_path_is_reported_as_error(tmp_path):
    result = runner.invoke(app, [str(tmp_path / "does-not-exist")])
    assert result.exit_code == 1
    assert "is not a git repository" in result.stdout
