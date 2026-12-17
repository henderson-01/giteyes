# giteyes 👀

A terminal dashboard for exploring git commit activity: heatmaps, recent commits, contributor rankings, and file churn hotspots. Select a commit and the dashboard updates live.

giteyes reads the `.git` folder of a repository on your machine. It needs no API keys and never contacts a remote.

> [!NOTE]
> Partial clones (`git clone --filter=...`) aren't supported, because Git fetches their missing data from the network. Use a full clone instead.

![Dashboard](images/Screenshot-Local.png)

---

## Installation

You'll need [uv](https://docs.astral.sh/uv/) installed.

**Try it once (nothing is installed permanently):**

```bash
uvx --from git+https://github.com/henderson-01/giteyes giteyes /path/to/your/repo
```

**Install it permanently:**

```bash
uv tool install git+https://github.com/henderson-01/giteyes
```

Then run it from inside any git repository:

```bash
cd /path/to/your/project
giteyes .
```

> [!NOTE]
> If `giteyes` isn't found after installing, run `uv tool update-shell` and open a new terminal.

<details>
<summary>Optional: shell alias for <code>uvx</code></summary>

If you'd rather not install permanently, add this alias to `~/.bashrc` or `~/.zshrc`:

```bash
alias giteyes="uvx --from git+https://github.com/henderson-01/giteyes giteyes"
```

Then reload your shell (or open a new terminal). `giteyes` will now run through `uvx` each time.

</details>

---

## Usage

Pass giteyes the path to a git repository. It defaults to the current folder:

```bash
giteyes                      # current folder
giteyes .                    # same as above
giteyes /path/to/other-repo  # any other local repository
```

### Controls

| Key | Action       |
| --- | ------------ |
| `r` | Refresh data |
| `q` | Quit         |

---

## Contributing

Want to build from source or contribute? See [DEVELOPMENT.md](DEVELOPMENT.md) for setup, testing, and architecture, and [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

MIT, see [LICENSE](LICENSE).
