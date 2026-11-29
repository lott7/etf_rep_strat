"""Convert names and data frame columns to snake case."""

import re

import pandas as pd


def camel_to_snake(name: str) -> str:
    """Convert a single camelCase string to snake_case."""
    if not isinstance(name, str):
        return name
    name = name.replace(" ", "")
    name = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def convert_columns_to_snake_case(df: pd.DataFrame) -> pd.DataFrame:
    """Convert all camelCase column names to snake_case."""
    df.columns = [camel_to_snake(col) for col in df.columns]
    return df
