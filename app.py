from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from data_processor import DEFAULT_DATA_PATH, dataframe_overview, load_orders_data
from local_ai_agent import LocalSupplyChainAgent, UnsafeCodeError
from visualization import create_visualization, format_result


st.set_page_config(page_title="Supply Chain AI Copilot", layout="wide")


def initialize_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = LocalSupplyChainAgent()
    if "message_counter" not in st.session_state:
        st.session_state.message_counter = 0


def render_sidebar() -> pd.DataFrame:
    st.sidebar.title("Data Source")
    uploaded_file = st.sidebar.file_uploader("Upload shipment orders CSV", type=["csv"])

    if uploaded_file is not None:
        df = load_orders_data(uploaded_file)
        st.sidebar.success("Using uploaded dataset.")
    else:
        df = load_orders_data(DEFAULT_DATA_PATH)
        st.sidebar.info(f"Using sample dataset: {Path(DEFAULT_DATA_PATH).name}")

    overview = dataframe_overview(df)
    st.sidebar.metric("Rows", overview["rows"])
    st.sidebar.caption("Columns")
    st.sidebar.write(", ".join(overview["columns"]))

    if "average_delay" in overview:
        st.sidebar.metric("Average Delay", f'{overview["average_delay"]:.2f} days')
        st.sidebar.metric("Max Delay", f'{overview["max_delay"]:.2f} days')

    return df


def render_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        message_id = message.get("id", "message")

        if message["role"] == "assistant":
            result = message.get("result")
            if isinstance(result, pd.DataFrame):
                st.dataframe(result, width="stretch")
            elif isinstance(result, pd.Series):
                st.dataframe(result.to_frame(name="value"), width="stretch")
            elif result is not None:
                st.write(result)

            if message.get("figure") is not None:
                st.plotly_chart(message["figure"], width="stretch", key=f"{message_id}-figure")

            if message.get("code"):
                with st.expander("Generated pandas code"):
                    st.code(message["code"], language="python")


def handle_question(df: pd.DataFrame, question: str) -> None:
    user_message = {
        "id": f"user-{st.session_state.message_counter}",
        "role": "user",
        "content": question,
    }
    st.session_state.message_counter += 1
    st.session_state.messages.append(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing locally..."):
            try:
                response = st.session_state.agent.run_question(df, question)
                figure = create_visualization(response.result)
                summary = response.summary or format_result(response.result)
                if response.used_fallback:
                    summary = (
                        "Model output could not be executed safely. Showing fallback dataset summary instead.\n\n"
                        f"{summary}"
                    )
                assistant_message = {
                    "id": f"assistant-{st.session_state.message_counter}",
                    "role": "assistant",
                    "content": summary,
                    "result": response.result,
                    "figure": figure,
                    "code": response.code,
                }
                st.session_state.message_counter += 1
                render_message(assistant_message)
                st.session_state.messages.append(
                    assistant_message
                )
            except UnsafeCodeError as exc:
                st.error(f"Blocked generated code: {exc}")
                st.session_state.messages.append(
                    {
                        "id": f"assistant-{st.session_state.message_counter}",
                        "role": "assistant",
                        "content": f"Blocked generated code: {exc}",
                    }
                )
                st.session_state.message_counter += 1
            except Exception as exc:
                st.error(f"Local analysis failed: {exc}")
                st.session_state.messages.append(
                    {
                        "id": f"assistant-{st.session_state.message_counter}",
                        "role": "assistant",
                        "content": f"Local analysis failed: {exc}",
                    }
                )
                st.session_state.message_counter += 1


def main() -> None:
    initialize_state()
    df = render_sidebar()

    st.title("Supply Chain AI Copilot (Local Edition)")
    st.caption(
        "Local-first shipment analysis using pandas, Streamlit, Plotly, Ollama, and phi3:mini."
    )

    for message in st.session_state.messages:
        render_message(message)

    question = st.chat_input(
        "Ask a supply chain question, for example: Which warehouse has the highest shipping delay?"
    )
    if question:
        handle_question(df, question)


if __name__ == "__main__":
    main()
