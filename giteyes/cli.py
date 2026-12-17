"""Command-line entrypoint: `giteyes [PATH]`."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import typer

from . import git_data
from .app import GiteyesApp
from .sources.local import LocalGitSource

app = typer.Typer(add_completion=False, help="A terminal dashboard for git activity.")


def _version_callback(show_version: bool) -> None:
    if not show_version:
        return
    try:
        current_version = version("giteyes")
    except PackageNotFoundError:
        current_version = "0.0.0-dev"
    typer.echo(f"giteyes {current_version}")
    raise typer.Exit()


@app.command()
def main(
    target: str = typer.Argument(
        ".",
        help="Path to a local git repository.",
    ),
    _version_: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """Launch the Giteyes dashboard for a local git repository."""
    try:
        source = LocalGitSource(Path(target))
    except (git_data.NotAGitRepoError, git_data.PartialCloneError) as exc:
        typer.secho(str(exc), fg=typer.colors.RED)
        raise typer.Exit(code=1) from exc

    GiteyesApp(source, weeks=13).run()


if __name__ == "__main__":
    app()
