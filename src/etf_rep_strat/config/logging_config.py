from __future__ import annotations

import logging
from pathlib import Path
from typing import cast

from util.logging_config import configure_logging

REPO_ROOT = Path(__file__).parents[3].resolve()


def get_logger(level: str = "INFO") -> logging.Logger:
    """Configure and return the etf_rep_strat logger.

    Logs to <repo_root>/logs/etf_rep_strat.log (rotating) plus the console.
    """
    return cast(
        logging.Logger,
        configure_logging("etf_rep_strat", log_dir=REPO_ROOT / "logs", level=level),
    )
