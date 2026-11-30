# etf_rep_strat

Small Python workspace for ETF replication strategy work.

## Setup

Package management uses [uv](https://github.com/astral-sh/uv). This project expects the shared virtual environment at `%USERPROFILE%\.venvs\py313`.

Activate it with:

```bash
source ~/.venvs/py313/Scripts/activate
```

The local, git-ignored `src/etf_rep_strat/config/settings.py` supplies `ENV_PATH`
as a `pathlib.Path` for exports, plus `ETF_TICKER` and `URL` for the execution
notebook. Create it locally before running the scraper or notebook.

## Project Layout

- `src/` - package source code
- `tests/` - automated tests
- `notebooks/` - exploration and analysis notebooks
- `_data/` - local input data and exports (git-ignored)
