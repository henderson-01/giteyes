## Development

### Setup from a Local Clone

```bash
git clone https://github.com/henderson-01/giteyes.git
cd giteyes
uv sync
```

This creates a `.venv`, installs the dependencies from the lockfile, and installs the project in editable mode.

To run your local checkout:

```bash
uv run giteyes .                                    # current folder
uv run giteyes /path/to/other-repo                  # another local repo
```

To test the checkout the same way end users run it, use `uvx`:

```bash
uvx --no-cache --from . giteyes ../other-repo
```

`--no-cache` makes sure uv builds the current checkout rather than reusing an earlier build.

### Running the Tests

Install the development dependencies first:

```bash
uv sync --extra dev
```

Then run the test suite:

```bash
uv run pytest
```

Tests build a real throwaway git repo with scripted, dated commits (see `tests/conftest.py`), exercising the actual code paths without touching your broader filesystem. The Textual UI is tested headlessly via `App.run_test()`, making it CI-friendly.

---

### Architecture

* `giteyes/git_data.py` Pure functions turning a `git.Repo` into plain data structures. Completely decoupled from the UI for easy testing.
* `giteyes/sources/` Contains the `DataSource` interface and its implementation, `LocalGitSource`. The UI only interacts with the interface.
* `giteyes/widgets/` Small Textual widgets, each responsible for rendering one specific piece of data (e.g., the heatmap or the commit table).
* `giteyes/app.py` The main Textual `App` that composes the widgets and wires them to the provided `DataSource`.
* `giteyes/cli.py` The Typer entrypoint. It opens the target path as a local git repository, then launches the app.

### Project Structure

*Should look something like this:*

```text
giteyes
├── .github
│   ├──  ISSUE_TEMPLATE
│   │    ├──  bug_report.md
│   │    ├──  config.yml
│   │    ├──  feature_request.md
│   ├──  PULL_REQUEST_TEMPLATE.md
│   ├──  SECURITY.md
├── giteyes
│   ├── sources
│   │   ├── __init__.py
│   │   └── local.py
│   ├── widgets
│   │   ├── __init__.py
│   │   ├── commits.py
│   │   ├── contributors.py
│   │   ├── heatmap.py
│   │   └── hotspots.py
│   ├── __init__.py
│   ├── app.py
│   ├── app.tcss
│   ├── cli.py
│   ├── git_data.py
│   ├── models.py
├── images
│   └── Screenshot-Local.png
├── tests
│   ├── conftest.py
│   ├── test_app.py
│   ├── test_cli.py
│   ├── test_git_data.py
│   ├── test_heatmap_hover.py
│   └── test_widget_resize.py
├── .gitignore
├── CODE_OF_CONDUCT.md
├── DEVELOPMENT.md 
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── uv.lock
```

---

### Troubleshooting

**`giteyes` not found after `uv tool install`:** run `uv tool update-shell`, then open a new terminal.

**Stale or corrupted packages:** clear uv's cache. It will be re-downloaded when needed.

```bash
uv cache clean
```
