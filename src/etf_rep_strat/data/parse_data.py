"""Parse ETF and broker holdings files into data frames."""

from pathlib import Path

import numpy as np
import pandas as pd

from etf_rep_strat.utils.utils import convert_columns_to_snake_case


def parse_etf_holdings(file_path: Path) -> pd.DataFrame:
    """Parse scraped ETF holdings data."""
    holdings_data = pd.read_csv(
        file_path, dtype={"cusip": str}, parse_dates=["as_of_date", "price_date"]
    )
    holdings_data = convert_columns_to_snake_case(holdings_data)

    # Data wrangling
    holdings_data = holdings_data.rename(columns={"ticker": "symbol"}).assign(
        benchmark_weight=round(
            pd.to_numeric(holdings_data["weight"].str.replace("%", ""), errors="raise") / 100, 4
        ),
        **{
            "last_price": pd.to_numeric(
                holdings_data["last_price"].str.replace("$", "").str.replace(",", "")
            )
        },
    )

    return holdings_data


def parse_ib_holdings(file_path: Path) -> pd.DataFrame:
    """Parse holdings file from Interactive Brokers."""
    # Find the second header row by reading the file and checking for ClientAccountID
    with open(file_path) as f:
        for i, line in enumerate(f):
            if "ClientAccountID" in line and i > 0:
                header_row = i
                break

    # Read actual data starting from second header
    ib_cash_data = pd.read_csv(file_path, nrows=header_row - 1, parse_dates=["ToDate"])
    ib_positons_data = pd.read_csv(
        file_path, usecols=range(0, 19), skiprows=header_row, parse_dates=["ReportDate"]
    )

    ib_cash_data = (
        ib_cash_data.rename(
            columns={
                "LevelOfDetail": "SubCategory",
                "ToDate": "ReportDate",
                "EndingCash": "PositionValue",
            },
        )
        .assign(Quantity=1)
        .copy()
    )

    cols = [
        "ClientAccountID",
        "CurrencyPrimary",
        "SubCategory",
        "ReportDate",
        "Quantity",
        "PositionValue",
        "DividendsYTD",
    ]
    ib_positons_data["DividendsYTD"] = np.nan

    ib_data = pd.concat([ib_positons_data, ib_cash_data[cols]], ignore_index=True)

    # Data wrangling
    ib_data = convert_columns_to_snake_case(ib_data)
    ib_data = ib_data.rename(
        columns={"report_date": "as_of_date", "mark_price": "prev_close_price"}
    )
    ib_data = ib_data.loc[~ib_data["sub_category"].isin(["currency"])]

    return ib_data
