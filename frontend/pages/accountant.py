import pandas as pd
import streamlit as st

from services.chat_service import ask_accountant


def render_message(message):
    role = message.get("role")
    content = message.get("content")

    if role == "user":
        st.chat_message("user").markdown(str(content))
        return

    with st.chat_message("assistant"):

        # Charts
        if message.get("type") == "chart":
            chart = message.get("data")

            if chart:
                df = pd.DataFrame(chart["data"])

                if chart["type"] == "line_chart":
                    st.line_chart(df.set_index(chart["x"]))

                elif chart["type"] == "bar_chart":
                    st.bar_chart(df.set_index(chart["x"]))

            return

        # Tables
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

        # KPI Cards
        if isinstance(content, dict):

            cols = st.columns(len(content))

            for i, (k, v) in enumerate(content.items()):
                cols[i].metric(k, str(v))

            return

        # Normal text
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