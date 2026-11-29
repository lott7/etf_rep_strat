"""Retrieve current and historical prices from Yahoo Finance."""

from typing import cast

import pandas as pd
import yfinance as yf
from curl_cffi.requests import Session


def get_latest_prices(tickers: list[str]) -> dict[str, float | None]:
    """Return the latest Yahoo Finance price for each ticker as a dictionary."""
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
    """Download historical Yahoo Finance data for a list of tickers and return it long-form."""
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
