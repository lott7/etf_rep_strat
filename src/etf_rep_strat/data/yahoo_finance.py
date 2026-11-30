"""Retrieve current and historical prices from Yahoo Finance."""

from typing import cast

import pandas as pd
import yfinance as yf
from curl_cffi.requests import Session


def get_latest_prices(tickers: list[str]) -> dict[str, float | None]:
    """Return the latest Yahoo Finance price for each ticker.

    Args:
        tickers: Ticker symbols to look up.

    Returns:
        Mapping of ticker to last price, or None when Yahoo returns no price.
    """
    session = Session(impersonate="chrome")
    prices: dict[str, float | None] = {}

    for ticker in tickers:
        t = yf.Ticker(ticker, session=session)
        prices[ticker] = t.fast_info.get("lastPrice")

    return prices


def get_historical_data(
    tickers: list[str],
    start_date: str,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Download historical Yahoo Finance data for a list of tickers and return it long-form.

    Args:
        tickers: Ticker symbols to download.
        start_date: First date to download, as a date string such as `2025-01-31`.
        end_date: Last date for the download, passed to Yahoo Finance as is. If None, the
            download runs to the latest available data.

    Returns:
        One row per ticker and date. Downloads with a column level per ticker are stacked into
        long form and sorted by `Ticker` then `Date`. If Yahoo Finance returns no data, an
        empty frame with the columns `Date`, `Ticker`, `Open`, `High`, `Low`, `Close`,
        `Adj Close` and `Volume`.
    """
    session = Session(impersonate="chrome")
    yf_tickers = yf.Tickers(tickers=tickers, session=session)

    if end_date is None:
        df = yf_tickers.download(start=start_date)
    else:
        df = yf_tickers.download(start=start_date, end=end_date)

    if df.empty:
        return pd.DataFrame(
            columns=["Date", "Ticker", "Open", "High", "Low", "Close", "Adj Close", "Volume"]
        )

    if isinstance(df.columns, pd.MultiIndex):
        df = (
            df.stack(level=1, future_stack=True)
            .reset_index()
            .rename(columns={"level_1": "Ticker"})
            .sort_values(["Ticker", "Date"])
        )

    return cast(pd.DataFrame, df)
