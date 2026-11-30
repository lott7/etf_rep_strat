"""Parse ETF and broker holdings files into data frames."""

from pathlib import Path

import numpy as np
import pandas as pd

from etf_rep_strat.utils.utils import convert_columns_to_snake_case


def parse_etf_holdings(file_path: Path) -> pd.DataFrame:
    """Parse scraped ETF holdings data.

    Column names are converted to snake_case, `ticker` becomes `symbol`, `weight` becomes
    `benchmark_weight` as a fraction rounded to 4 decimals, and `last_price` becomes a number.

    Args:
        file_path: CSV file written by `ETFDataScraper.save_data`. It must have `cusip`,
            `as_of_date`, `price_date`, `ticker`, `weight` and `last_price` columns.

    Returns:
        Holdings with `as_of_date` and `price_date` parsed as dates.

    Raises:
        ValueError: If a weight cannot be converted to a number.
    """
    holdings_data = pd.read_csv(
        file_path, dtype={"cusip": str}, parse_dates=["as_of_date", "price_date"]
    )
    holdings_data = convert_columns_to_snake_case(holdings_data)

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
    """Parse holdings file from Interactive Brokers.

    The file holds a cash section followed by a positions section, each with its own header row.
    Cash rows are mapped onto the positions columns, with `Quantity` set to 1, and currency
    rows are dropped.

    Args:
        file_path: Interactive Brokers CSV report. The first line is the cash header and the
            next line containing `ClientAccountID` is the positions header.

    Returns:
        Positions and cash balances with snake_case columns, where `report_date` is renamed
        `as_of_date` and `mark_price` is renamed `prev_close_price`.
    """
    # The cash and positions sections each start with a header row containing ClientAccountID.
    with open(file_path) as f:
        for i, line in enumerate(f):
            if "ClientAccountID" in line and i > 0:
                header_row = i
                break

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

    ib_data = convert_columns_to_snake_case(ib_data)
    ib_data = ib_data.rename(
        columns={"report_date": "as_of_date", "mark_price": "prev_close_price"}
    )
    ib_data = ib_data.loc[~ib_data["sub_category"].isin(["currency"])]

    return ib_data
