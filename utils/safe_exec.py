from __future__ import annotations

from typing import Any

import pandas as pd


def run_safe(code: str, df: pd.DataFrame) -> Any:
    safe_globals = {
        "__builtins__": {},
        "pd": pd,
        "df": df.copy(),
    }
    local_vars: dict[str, Any] = {}
    exec(code, safe_globals, local_vars)
    return local_vars.get("result", "No result produced")
