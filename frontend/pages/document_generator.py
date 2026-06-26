import streamlit as st

from services.workspace_service import generate_document


def render():
    st.title("Document Generator")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    col1, col2 = st.columns(2)
    with col1:
        document_type = st.selectbox(
            "Document Type",
            [
                "Profit and Loss Statement",
                "Balance Sheet",
                "Audit Report",
                "Tax Report",
                "Compliance Document",
                "Management Summary",
                "Financial Statement",
                "Invoice",
                "Client Letter",
                "CA Documentation",
            ],
        )
    with col2:
        fmt = st.selectbox("Format", ["pdf", "word", "excel", "txt"], format_func=str.upper)

    include_cover = st.checkbox("Include executive cover section", value=True)
    include_workpapers = st.checkbox("Include audit workpaper summary", value=True)
    st.caption(
        f"Options selected: cover={include_cover}, workpapers={include_workpapers}. "
        "The generated document uses uploaded data, KPIs, tax summary, and audit findings."
    )

    if st.button("Generate Document", type="primary", use_container_width=True):
        with st.spinner("Generating professional document..."):
            response = generate_document(st.session_state.file_id, document_type, fmt)

        if response.status_code != 200:
            st.error(response.text)
            return

        extension = {"pdf": "pdf", "word": "doc", "excel": "xlsx", "txt": "txt"}[fmt]
        mime = {
            "pdf": "application/pdf",
            "word": "application/msword",
            "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "txt": "text/plain",
        }[fmt]
        st.download_button(
            "Download Generated Document",
            data=response.content,
            file_name=f"{document_type.replace(' ', '_')}.{extension}",
            mime=mime,
            use_container_width=True,
        )
