"""Scrape and save ETF holdings from provider webpages."""

import datetime
import re

import pandas as pd
import requests
from bs4 import BeautifulSoup

from etf_rep_strat.config.logging_config import get_logger
from etf_rep_strat.config.settings import ENV_PATH

logger = get_logger()


class ETFDataScraper:
    """Scrape ETF holdings from a provider webpage."""

    def __init__(self, etf_ticker: str, url: str) -> None:
        """Initialize the target ticker and provider URL."""
        self.etf_ticker = etf_ticker
        self.url = url
        self.response: requests.Response | None = None
        self.holdings_df = pd.DataFrame()

    def scrape_data(self, user_agent: str | None = None) -> None:
        """Fetch the provider webpage, logging request failures."""
        # Headers to mimic a real browser
        headers: dict[str, str] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        if user_agent:
            headers["User-Agent"] = user_agent

        try:
            self.response = requests.get(self.url, headers=headers)
            self.response.raise_for_status()
        except requests.RequestException:
            logger.exception("Error fetching the webpage: %s", self.url)
            self.response = None

    def unpack_data(self) -> None:
        """Parse holdings and timestamps from the fetched webpage.

        Raises:
            RuntimeError: If no response is available or holdings lack required date markers.
        """
        if self.response is None:
            raise RuntimeError("No response available; call scrape_data() first.")

        # Parse the html
        soup = BeautifulSoup(self.response.content, "html.parser")

        # Search pattern
        pattern = re.compile(r"Holdings\s+as\s+of\s+([A-Za-z]+\s+\d{1,2},\s*\d{4})", re.I)
        m = pattern.search(soup.get_text(" ", strip=True))
        if m:
            logger.info(m.group())

        price_pattern = re.compile(
            r"Prices\s+as\s+of\s+([A-Za-z]+\s+\d{1,2},\s+\d{4}\s+\d{1,2}:\d{2}\s+(?:AM|PM)\s+\w+)",
            re.I,
        )
        price_match = price_pattern.search(soup.get_text(" ", strip=True))
        if price_match:
            logger.info("Prices as of %s", price_match.group(1))

        # Look for tables
        tables = soup.find_all("table")

        if not tables:
            logger.warning("No tables found on the given page: %s", self.url)
            return

        holdings_data: list[dict[str, str]] = []
        for table in tables:
            # Get the header of the table
            headers_row = table.find("tr")
            if headers_row:
                headers = [th.get_text(strip=True) for th in headers_row.find_all(["th", "td"])]

                # Skip if table doesn't contain holdings data
                if not any(
                    keyword in " ".join(headers).lower()
                    for keyword in ["ticker", "cusip", "name", "weight"]
                ):
                    continue

                # Extract all rows
                rows = table.find_all("tr")[1:]  # Skip header

                for row in rows:
                    cells = row.find_all(["th", "td"])
                    if cells:
                        row_data = [cell.get_text(strip=True) for cell in cells]
                        if len(row_data) == len(headers):
                            holdings_data.append(dict(zip(headers, row_data, strict=True)))
        if holdings_data:
            self.holdings_df = pd.DataFrame(holdings_data)
            if m is None or price_match is None:
                raise RuntimeError("Expected holdings and price date markers were not found.")
            self.holdings_df["as_of_date"] = datetime.datetime.strptime(
                m.group(1), "%B %d, %Y"
            ).date()
            self.holdings_df["price_date"] = datetime.datetime.strptime(
                price_match.group(1).rsplit(" ", 1)[0], "%B %d, %Y %I:%M %p"
            )
            logger.info("Successfully scraped %d holdings.", len(self.holdings_df))

    def save_data(self) -> None:
        """Save the holdings data to a dated CSV file."""
        file_path = ENV_PATH / "_data" / self.etf_ticker.upper()
        if not file_path.exists():
            logger.info("Creating folders: %s", file_path)
            file_path.mkdir(parents=True, exist_ok=True)

        file_name = (
            self.etf_ticker
            + f"_holdings_{self.holdings_df['as_of_date'].values[0].strftime('%Y-%m-%d')}.csv"
        )
        self.holdings_df.to_csv(file_path / file_name, index=False)

    def scrape_holdings_data(self, save_data: bool = False) -> None:
        """Fetch and parse ETF holdings, optionally saving them to CSV."""
        self.scrape_data()
        self.unpack_data()
        if save_data:
            self.save_data()
