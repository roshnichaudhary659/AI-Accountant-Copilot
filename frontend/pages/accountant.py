import pandas as pd
import numpy as np
import streamlit as st

from services.chat_service import ask_accountant

def format_value(key, value):
    print("Formatting:", key, value)    
    """
    Format values for display.
    """

    if isinstance(value, (np.integer, int)):
        return f"{value:,}"

    if isinstance(value, (np.floating, float)):

        if any(word in key.lower() for word in [
            "margin",
            "ratio",
            "%",
            "percent",
        ]):
            return f"{value:,.2f}%"

        if any(word in key.lower() for word in [
            "revenue",
            "expense",
            "profit",
            "income",
            "cash",
            "balance",
            "sales",
            "cost",
            "amount",
        ]):
            return f"{value:,.2f}"

        return f"{value:,.2f}"

    return str(value)


def render_report(report):

    if not isinstance(report, dict):
        st.write(report)
        return

    cols = st.columns(min(3, len(report)))

    i = 0

    for key, value in report.items():

        if isinstance(value, (dict, list)):
            continue

        cols[i % 3].metric(
            key,
            format_value(key, value),
        )

        i += 1

    for key, value in report.items():

        if isinstance(value, list):

            st.subheader(key)

            st.dataframe(
                pd.DataFrame(value),
                use_container_width=True,
            )

        elif isinstance(value, dict):

            st.subheader(key)

            render_report(value)

def render_message(message):
    role = message.get("role")
    content = message.get("content")

    if role == "user":
        st.chat_message("user").markdown(str(content))
        return

    with st.chat_message("assistant"):

        if message.get("type") == "chart":
            chart = message.get("data")

            if chart:
                df = pd.DataFrame(chart["data"])

                if chart["type"] == "line_chart":
                    st.line_chart(df.set_index(chart["x"]))

                elif chart["type"] == "bar_chart":
                    st.bar_chart(df.set_index(chart["x"]))

            return

        if message.get("type") == "table":
            data = message.get("data")

            if isinstance(data, list):
                st.dataframe(
                    pd.DataFrame(data),
                    use_container_width=True,
                )
            elif isinstance(data, dict):
                st.dataframe(
                    pd.DataFrame([data]),
                    use_container_width=True,
                )

            return

        if message.get("type") == "report":
            render_report(message.get("data"))
            return

        if isinstance(content, dict):
            render_report(content)
            return

        st.markdown(str(content))


def submit_question(question):
    clean_question = question.strip()

    if not clean_question:
        st.warning("Please enter a question.")
        return

    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": clean_question,
        }
    )

    with st.spinner("Analyzing financial data..."):
        response = ask_accountant(
            file_id=st.session_state.file_id,
            question=clean_question,
        )

        result = response.get("result")
    response_type = response.get("type", "text")

    if response_type == "table":
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "type": "table",
                "data": result,
                "content": "",
            }
        )

    elif response_type == "chart":
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "type": "chart",
                "data": result,
                "content": "",
            }
        )

    elif response_type == "report":
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "type": "report",
                "data": result,
                "content": "",
            }
        )

    else:
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "type": "text",
                "content": result,
            }
        )

def render(dashboard=None):

    st.title("AI Chat Assistant")

    if not st.session_state.get("file_id"):
        st.warning("Please upload a dataset first.")
        return

    st.caption(
        "Ask accounting, audit, tax, reconciliation, forecasting, or reporting questions about the uploaded data."
    )

    prompts = [
        "What is my total revenue?",
        "Estimate net profit",
        "Generate Profit & Loss Statement",
        "Generate Trial Balance",
        "Generate Balance Sheet",
        "Generate Cash Flow Statement",
        "Generate CFO Report",
        "Show Financial KPIs",
        "Variance Analysis",
        "Detect Duplicate Payments",
        "Show High Value Transactions",
        "Generate Fraud Score",
        "Show Unusual Transactions",
        "Generate Risk Summary",
        "Find Weekend Transactions",
        "Find Missing Descriptions",
    ]

    cols = st.columns(4)

    for index, prompt in enumerate(prompts):
        if cols[index % 4].button(
            prompt,
            key=f"prompt_{index}",
            use_container_width=True,
        ):
            submit_question(prompt)

    st.divider()

    history = st.session_state.get("chat_history", [])

    if not history:
        st.info("Your answers will appear here.")

    for message in history[-20:]:
        render_message(message)

    question = st.chat_input("Ask your AI Chartered Accountant...")

    if question:
        submit_question(question)
        st.rerun()

    if st.button("🗑 Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()