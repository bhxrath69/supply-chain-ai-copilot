from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


DATE_COLUMNS = ("Order_Date", "Ship_Date")
DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "orders.csv"


@dataclass
class DatasetMetadata:
    row_count: int
    column_types: dict[str, str]
    sample_values: dict[str, list[str]]


def load_orders_data(file_source: str | Path | Any | None = None) -> pd.DataFrame:
    source = file_source or DEFAULT_DATA_PATH
    df = pd.read_csv(source)
    return preprocess_orders(df)


def preprocess_orders(df: pd.DataFrame) -> pd.DataFrame:
    processed = df.copy()

    for column in DATE_COLUMNS:
        if column in processed.columns:
            processed[column] = pd.to_datetime(processed[column], errors="coerce")

    if {"Order_Date", "Ship_Date"}.issubset(processed.columns):
        processing_days = (processed["Ship_Date"] - processed["Order_Date"]).dt.days
        processed["Processing_Time"] = processing_days
        processed["Shipping_Delay"] = processing_days

    return processed


def build_metadata(df: pd.DataFrame) -> DatasetMetadata:
    column_types = {column: str(dtype) for column, dtype in df.dtypes.items()}
    sample_values: dict[str, list[str]] = {}

    for column in df.columns:
        values = df[column].dropna().astype(str).head(3).tolist()
        sample_values[column] = values

    return DatasetMetadata(
        row_count=len(df),
        column_types=column_types,
        sample_values=sample_values,
    )


def schema_prompt(df: pd.DataFrame) -> str:
    metadata = build_metadata(df)
    parts = []

    for column in df.columns:
        samples = ", ".join(metadata.sample_values[column]) or "n/a"
        parts.append(f"{column} ({metadata.column_types[column]}): {samples}")

    return "; ".join(parts)


def dataframe_overview(df: pd.DataFrame) -> dict[str, Any]:
    overview: dict[str, Any] = {
        "rows": len(df),
        "columns": list(df.columns),
    }

    if "Shipping_Delay" in df.columns:
        overview["average_delay"] = round(float(df["Shipping_Delay"].mean()), 2)
        overview["max_delay"] = round(float(df["Shipping_Delay"].max()), 2)

    return overview
