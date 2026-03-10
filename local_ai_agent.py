from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Any

import pandas as pd
from ollama import Client

from data_processor import schema_prompt
from utils.code_cleaner import extract_python_code
from utils.prompt import EXPLANATION_PROMPT, RETRY_PROMPT, SYSTEM_PROMPT
from utils.safe_exec import run_safe


DEFAULT_MODEL = "phi3:mini"
FORBIDDEN_PATTERNS = (
    "import ",
    "open(",
    "__",
    "eval(",
    "exec(",
    "compile(",
    "input(",
    "os.",
    "sys.",
    "subprocess",
)


class UnsafeCodeError(ValueError):
    pass


@dataclass
class AgentResponse:
    code: str
    result: Any
    summary: str | None = None
    used_fallback: bool = False
    retried: bool = False


class LocalSupplyChainAgent:
    def __init__(self, model: str = DEFAULT_MODEL, host: str | None = None) -> None:
        self.model = model
        self.client = Client(host=host) if host else Client()

    def generate_code(self, df: pd.DataFrame, question: str) -> str:
        prompt = self._build_generation_prompt(df, question)
        return self._generate_code_from_prompt(prompt)

    def _build_generation_prompt(self, df: pd.DataFrame, question: str) -> str:
        return (
            f"{SYSTEM_PROMPT.strip()}\n\n"
            "DataFrame name: df\n"
            f"Columns: {schema_prompt(df)}\n"
            f"Question: {question}"
        )

    def _build_retry_prompt(
        self, df: pd.DataFrame, question: str, failed_code: str, error: Exception
    ) -> str:
        prompt = (
            f"{RETRY_PROMPT.strip()}\n\n"
            "DataFrame name: df\n"
            f"Columns: {schema_prompt(df)}\n"
            f"Question: {question}\n"
            f"Previous failed code: {failed_code}\n"
            f"Failure reason: {type(error).__name__}: {error}\n"
        )
        return prompt

    def _generate_code_from_prompt(self, prompt: str) -> str:

        response = self.client.generate(
            model=self.model,
            prompt=prompt,
            options={"temperature": 0, "num_predict": 180},
        )
        generated_code = self._clean_code(response["response"])
        print("Generated code:")
        print(generated_code)
        return generated_code

    def run_question(self, df: pd.DataFrame, question: str) -> AgentResponse:
        code = self.generate_code(df, question)
        try:
            result = execute_pandas_code(df, code)
            summary = self.explain_result(question, result)
            return AgentResponse(code=code, result=result, summary=summary, used_fallback=False)
        except Exception as first_error:
            retry_code = self._generate_code_from_prompt(
                self._build_retry_prompt(df, question, code, first_error)
            )
            try:
                result = execute_pandas_code(df, retry_code)
                summary = self.explain_result(question, result)
                return AgentResponse(
                    code=retry_code,
                    result=result,
                    summary=summary,
                    used_fallback=False,
                    retried=True,
                )
            except Exception:
                code = retry_code
            fallback = df.describe(include="all")
            return AgentResponse(code=code, result=fallback, summary=None, used_fallback=True, retried=True)

    @staticmethod
    def _clean_code(raw_response: str) -> str:
        cleaned = extract_python_code(raw_response)
        return _extract_python_code(cleaned)

    def explain_result(self, question: str, result: Any) -> str | None:
        prompt = (
            f"{EXPLANATION_PROMPT.strip()}\n\n"
            f"User question: {question}\n"
            f"Computed result:\n{_result_snapshot(result)}"
        )
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={"temperature": 0.2, "num_predict": 90},
            )
        except Exception:
            return None

        summary = response.get("response", "").strip()
        if not summary:
            return None
        return _clean_explanation(summary)


def execute_pandas_code(df: pd.DataFrame, code: str) -> Any:
    if not code:
        raise ValueError("Empty code from model")

    if code.strip().lower() == "none":
        raise ValueError("Model returned None")

    if _is_trivial_dataframe_return(code):
        raise ValueError("Model returned the full dataframe instead of an answer")

    if _is_incomplete_indexer_return(code):
        raise ValueError("Model returned an incomplete pandas indexer instead of an answer")

    validate_generated_code(code)
    return run_safe(code, df)


def validate_generated_code(code: str) -> None:
    lowered = code.lower()
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in lowered:
            raise UnsafeCodeError(f"Unsafe pattern detected: {pattern}")

    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as exc:
        raise UnsafeCodeError("Generated code is not valid Python.") from exc

    allowed_nodes = (
        ast.Module,
        ast.Assign,
        ast.Expr,
        ast.Name,
        ast.Load,
        ast.Store,
        ast.Constant,
        ast.Subscript,
        ast.Attribute,
        ast.Call,
        ast.Compare,
        ast.BoolOp,
        ast.BinOp,
        ast.UnaryOp,
        ast.List,
        ast.Tuple,
        ast.Dict,
        ast.Set,
        ast.Slice,
        ast.Index,
        ast.keyword,
        ast.And,
        ast.Or,
        ast.Not,
        ast.Eq,
        ast.NotEq,
        ast.Gt,
        ast.GtE,
        ast.Lt,
        ast.LtE,
        ast.In,
        ast.NotIn,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.Mod,
        ast.Pow,
        ast.USub,
        ast.UAdd,
        ast.BitAnd,
        ast.BitOr,
        ast.ListComp,
        ast.comprehension,
        ast.IfExp,
    )
    allowed_call_roots = {"df", "pd", "result"}
    has_result_assignment = False

    for node in ast.walk(tree):
        if not isinstance(node, allowed_nodes):
            raise UnsafeCodeError(f"Unsupported Python construct: {type(node).__name__}")

        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "result":
                    has_result_assignment = True

        if isinstance(node, ast.Call):
            root_name = _call_root_name(node.func)
            if root_name not in allowed_call_roots:
                raise UnsafeCodeError(f"Unsupported callable root: {root_name}")

        if isinstance(node, ast.Name) and node.id not in {"df", "pd", "result"}:
            raise UnsafeCodeError(f"Unsupported variable name: {node.id}")

    if not has_result_assignment:
        raise UnsafeCodeError("Generated code must assign to `result`.")


def _call_root_name(node: ast.AST) -> str | None:
    current = node
    while isinstance(current, (ast.Attribute, ast.Subscript)):
        current = current.value
    while isinstance(current, ast.Call):
        current = current.func
        while isinstance(current, (ast.Attribute, ast.Subscript)):
            current = current.value
    if isinstance(current, ast.Name):
        return current.id
    return None
def _extract_python_code(text: str) -> str:
    candidates: list[str] = []

    # Common fallback when the model adds a label before the code body.
    for marker in ("result =", "df[", "df.", "pd."):
        index = text.find(marker)
        if index != -1:
            candidates.append(text[index:].strip())

    # Keep only assignment/call lines if the model wrapped code in prose.
    code_lines = []
    result_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("result =", "result=", "df", "pd.")):
            code_lines.append(stripped)
        if stripped.startswith(("result =", "result=")):
            result_lines.append(stripped)
    if code_lines:
        candidates.append("\n".join(code_lines))
    if result_lines:
        candidates = _result_line_candidates(result_lines) + candidates

    candidates.append(text)

    for candidate in candidates:
        try:
            ast.parse(candidate, mode="exec")
            if not _is_incomplete_indexer_return(candidate):
                return candidate
        except SyntaxError:
            continue

    return text


def _is_trivial_dataframe_return(code: str) -> bool:
    normalized = "".join(code.split()).lower()
    return normalized in {
        "result=df",
        "result=df.copy()",
        "result=pd.dataframe(df)",
    }


def _is_incomplete_indexer_return(code: str) -> bool:
    normalized = "".join(code.split()).lower()
    return normalized in {
        "result=df.loc",
        "result=df.iloc",
        "result=df.at",
        "result=df.iat",
    }


def _result_line_candidates(lines: list[str]) -> list[str]:
    candidates: list[str] = []

    for line in lines:
        if _is_incomplete_indexer_return(line) or _is_trivial_dataframe_return(line):
            continue
        candidates.append(line)

    # Prefer the most substantial candidate first. Small models often emit
    # several one-line guesses; sorting by richness helps avoid trivial outputs.
    return sorted(candidates, key=_candidate_score, reverse=True)


def _candidate_score(code: str) -> tuple[int, int]:
    lowered = code.lower()
    signal = sum(
        token in lowered
        for token in (
            "groupby(",
            "value_counts(",
            "mean(",
            "sum(",
            "count(",
            "idxmax(",
            "mode(",
            ".loc[",
            "[[",
        )
    )
    return (signal, len(code))


def _result_snapshot(result: Any) -> str:
    if isinstance(result, pd.DataFrame):
        return result.head(8).to_string(index=False)
    if isinstance(result, pd.Series):
        return result.head(8).to_string()
    return str(result)


def _clean_explanation(text: str) -> str:
    cleaned = extract_python_code(text).strip()
    cleaned = cleaned.replace("```", "").strip()
    return cleaned
