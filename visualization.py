from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px


def create_visualization(result: Any):
    if isinstance(result, pd.Series):
        series = result.reset_index()
        series.columns = ["category", "value"]
        return px.bar(series, x="category", y="value", title="Query Result")

    if isinstance(result, pd.DataFrame):
        if result.empty:
            return None

        numeric_columns = result.select_dtypes(include="number").columns.tolist()
        label_columns = [column for column in result.columns if column not in numeric_columns]

        if len(numeric_columns) == 1 and label_columns:
            return px.bar(
                result,
                x=label_columns[0],
                y=numeric_columns[0],
                title="Query Result",
            )

        if len(numeric_columns) >= 2:
            return px.scatter(
                result,
                x=numeric_columns[0],
                y=numeric_columns[1],
                title="Query Result",
            )

    if isinstance(result, (int, float)):
        frame = pd.DataFrame({"metric": ["Value"], "value": [result]})
        return px.bar(frame, x="metric", y="value", title="Query Result")

    return None


def format_result(result: Any) -> str:
    if result is None:
        return "I could not compute a result from the generated code."

    if isinstance(result, pd.DataFrame):
        if result.empty:
            return "I ran the analysis, but it returned no rows."

        if len(result) == 1:
            row = result.iloc[0]
            parts = [f"{column} = {_format_value(value)}" for column, value in row.items()]
            return "I found one matching result: " + ", ".join(parts) + "."

        preview = result.head(3)
        numeric_columns = preview.select_dtypes(include="number").columns.tolist()
        label_columns = [column for column in preview.columns if column not in numeric_columns]
        if len(numeric_columns) == 1 and label_columns:
            top_row = preview.iloc[0]
            return (
                f"I found {len(result)} rows. "
                f"The leading result is {_format_value(top_row[label_columns[0]])} "
                f"with {_format_value(top_row[numeric_columns[0]])}."
            )

        return f"I found {len(result)} rows. The table below shows the result."

    if isinstance(result, pd.Series):
        if result.empty:
            return "I ran the analysis, but it returned no values."

        if result.dtype == "object":
            values = ", ".join(_format_value(value) for value in result.head(5).tolist())
            extra = "" if len(result) <= 5 else ", ..."
            return f"I found {len(result)} values: {values}{extra}."

        top_label = result.index[0]
        top_value = result.iloc[0]
        return (
            f"I found {len(result)} grouped values. "
            f"The top result is {_format_value(top_label)} with {_format_value(top_value)}."
        )

    if isinstance(result, (int, float)):
        return f"The answer is {_format_value(result)}."

    return f"The answer is {_format_value(result)}."


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.2f}"
    if isinstance(value, (pd.Timestamp, pd.Timedelta)):
        return str(value)
    return str(value)
