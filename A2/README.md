# PML Assignment 2

Python environment managed with [uv](https://docs.astral.sh/uv/) (Python 3.14).

```powershell
uv sync                 # create/update .venv from uv.lock
uv run pytest           # run tests
uv run python scripts/<script>.py
uv add <package>        # add a dependency
```

Layout: `src/pml_a2/` (importable code), `scripts/` (entry points), `notebooks/`,
`tests/`, `data/`, `report/` (LaTeX).
