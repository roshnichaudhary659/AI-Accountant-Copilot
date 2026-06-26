import pandas as pd
import streamlit as st

from services.chat_service import ask_accountant


def render_message(message):
    role = message.get("role")
    content = message.get("content", "")

    if role == "user":
        st.chat_message("user").markdown(content)
        return

    with st.chat_message("assistant"):
        if message.get("type") == "table" and isinstance(message.get("data"), list):
            st.dataframe(pd.DataFrame(message["data"]), use_container_width=True)
        else:
            st.markdown(str(content))


def submit_question(question):
    clean_question = question.strip()
    if not clean_question:
        st.warning("Please enter a question.")
        return

    st.session_state.chat_history.append(
        {"role": "user", "content": clean_question}
    )

    with st.spinner("Analyzing financial data..."):
        response = ask_accountant(
            file_id=st.session_state.file_id,
            question=clean_question,
        )

    result = response.get("result", "")
    response_type = response.get("type", "text")

    if response_type == "table" and isinstance(result, list):
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": "Here is the analysis table:",
                "type": "table",
                "data": result,
            }
        )
    else:
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": str(result),
                "type": "text",
            }
        )


def render(dashboard=None):
    st.title("AI Chat Assistant")

    if not st.session_state.get("file_id"):
        st.warning("Please upload a dataset first.")
        return

    st.caption("Ask accounting, audit, tax, reconciliation, forecasting, or reporting questions about the uploaded data.")

    prompts = [
        "What is my total revenue?",
        "Find duplicate transactions",
        "What is my total expense?",
        "Estimate net profit",
        "Show numeric summary",
        "Which customer generated the highest sales?",
        "How many rows are in this dataset?",
        "List all columns",
    ]

    cols = st.columns(4)
    for index, prompt in enumerate(prompts):
        if cols[index % 4].button(prompt, key=f"prompt_{index}", use_container_width=True):
            submit_question(prompt)

    st.divider()

    chat_history = st.session_state.get("chat_history", [])
    if not chat_history:
        st.info("Your answers will appear here directly below each question.")

    for message in chat_history[-20:]:
        render_message(message)

    question = st.chat_input("Ask your AI Chartered Accountant...")
    if question:
        submit_question(question)
        render_message({"role": "user", "content": question})
        render_message(st.session_state.chat_history[-1])

    col1, col2 = st.columns([1, 5])
    if col1.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()
