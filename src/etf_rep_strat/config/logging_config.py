"""Configure logging for ETF data workflows."""

from __future__ import annotations

import logging
from typing import cast

from util.logging_config import EXTERNAL_LOG_ROOT, configure_logging


def get_logger(level: str = "INFO") -> logging.Logger:
    """Configure and return the etf_rep_strat logger.

    Logs to <external_log_root>/etf_rep_strat/etf_rep_strat.log (rotating) plus the console.

    Args:
        level: Logging level name, such as "INFO" or "DEBUG".

    Returns:
        The configured etf_rep_strat logger.
    """
    return cast(
        logging.Logger,
        configure_logging("etf_rep_strat", log_dir=EXTERNAL_LOG_ROOT, level=level),
    )
