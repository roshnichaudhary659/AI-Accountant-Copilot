import json

import pandas as pd
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from core.config import MODEL_NAME, OLLAMA_BASE_URL

llm = ChatOllama(
    model=MODEL_NAME,
    base_url=OLLAMA_BASE_URL,
    format="json",
    sync_client_kwargs={"timeout": 8},
)

prompt = ChatPromptTemplate.from_template("""
You are an expert AI Accountant Copilot for accountants, auditors, CFOs, and banking professionals.

Dataset columns:
{columns}

Dataset profile:
- Rows: {rows}
- Numeric columns: {numeric_columns}
- File: {file_name}

User question:
{question}

Data sample:
{sample}

Answer using accounting terminology. Reference the uploaded dataset.
When explaining calculations, show your reasoning clearly.
If audit or risk issues are relevant, mention them.

Return ONLY valid JSON:
{{
  "type": "text | table | chart",
  "result": "your answer (markdown allowed for text; JSON array of objects for table)"
}}
""")

chain = prompt | llm


def fallback_answer(question: str, df, file_name: str = "uploaded file"):
    question_lower = question.lower()
    numeric = df.select_dtypes(include="number")

    if "revenue" in question_lower:
        col = next((c for c in df.columns if "revenue" in str(c).lower() or "sales" in str(c).lower()), None)
        if col:
            return f"Total revenue from '{col}' in {file_name}: {df[col].sum():,.2f}"

    if "duplicate" in question_lower:
        count = int(df.duplicated().sum())
        return f"Found {count} duplicate rows in the dataset. Review these before posting to the general ledger."

    if "expense" in question_lower and not numeric.empty:
        col = next((c for c in df.columns if "expense" in str(c).lower() or "cost" in str(c).lower()), None)
        if col:
            return f"Total expenses from '{col}': {df[col].sum():,.2f}"

    if "column" in question_lower:
        return f"Columns in {file_name}: {', '.join(df.columns)}"

    if "row" in question_lower or "how many" in question_lower:
        return f"The dataset has {len(df)} rows and {len(df.columns)} columns."

    if not numeric.empty:
        summary = numeric.describe().round(2).to_string()
        return (
            "Ollama is unavailable. Here is a numeric summary from the uploaded dataset:\n\n"
            f"{summary}"
        )

    return (
        f"Ollama is unavailable. {file_name} is loaded with {len(df)} rows. "
        "Ask about revenue, expenses, duplicates, or accounting issues."
    )


def quick_accounting_answer(question: str, df, file_name: str = "uploaded file"):
    question_lower = question.lower()
    numeric = df.select_dtypes(include="number")

    revenue_col = next((c for c in df.columns if "revenue" in str(c).lower() or "sales" in str(c).lower() or "income" in str(c).lower()), None)
    expense_col = next((c for c in df.columns if "expense" in str(c).lower() or "cost" in str(c).lower() or "debit" in str(c).lower()), None)
    profit_col = next((c for c in df.columns if "profit" in str(c).lower() or "net" in str(c).lower()), None)
    customer_col = next((c for c in df.columns if "customer" in str(c).lower() or "client" in str(c).lower()), None)

    if any(term in question_lower for term in ["total revenue", "revenue", "sales"]) and revenue_col:
        total = pd.to_numeric(df[revenue_col], errors="coerce").sum()
        return {"type": "text", "result": f"Total revenue from `{revenue_col}` in {file_name}: {total:,.2f}."}

    if any(term in question_lower for term in ["total expense", "expenses", "cost"]) and expense_col:
        total = pd.to_numeric(df[expense_col], errors="coerce").sum()
        return {"type": "text", "result": f"Total expenses from `{expense_col}`: {total:,.2f}."}

    if "profit" in question_lower:
        if profit_col:
            total = pd.to_numeric(df[profit_col], errors="coerce").sum()
        elif revenue_col and expense_col:
            total = pd.to_numeric(df[revenue_col], errors="coerce").sum() - pd.to_numeric(df[expense_col], errors="coerce").sum()
        else:
            total = None
        if total is not None:
            return {"type": "text", "result": f"Estimated net profit: {total:,.2f}."}

    if "duplicate" in question_lower:
        count = int(df.duplicated().sum())
        return {"type": "text", "result": f"Found {count} duplicate row(s). Review duplicates before posting journals, reconciliation, or audit sign-off."}

    if customer_col and revenue_col and any(term in question_lower for term in ["highest sales", "top customer", "customer generated"]):
        grouped = df.groupby(customer_col)[revenue_col].sum().sort_values(ascending=False).head(10)
        return {
            "type": "table",
            "result": [
                {"customer": str(customer), "revenue": round(float(value), 2)}
                for customer, value in grouped.items()
            ],
        }

    if "column" in question_lower:
        return {"type": "text", "result": f"Columns in {file_name}: {', '.join(map(str, df.columns))}."}

    if "row" in question_lower or "how many" in question_lower:
        return {"type": "text", "result": f"The dataset has {len(df):,} rows and {len(df.columns):,} columns."}

    if "summary" in question_lower and not numeric.empty:
        rows = numeric.describe().round(2).reset_index().rename(columns={"index": "metric"}).to_dict(orient="records")
        return {"type": "table", "result": rows}

    return None


def ask_agent(metadata, question: str, df, file_name: str = "uploaded file"):
    numeric_columns = list(df.select_dtypes(include="number").columns)
    quick = quick_accounting_answer(question, df, file_name)
    if quick:
        return quick

    try:
        response = chain.invoke({
            "columns": metadata["columns"],
            "rows": len(df),
            "numeric_columns": ", ".join(numeric_columns) or "none",
            "file_name": file_name,
            "question": question,
            "sample": df.head(15).to_string(),
        })

        content = response.content.strip()
        try:
            parsed = json.loads(content)
            if isinstance(parsed, dict) and "type" in parsed and "result" in parsed:
                return parsed
        except json.JSONDecodeError:
            pass

        return {"type": "text", "result": content}

    except Exception as exc:
        print(f"Ollama request failed: {exc}")
        return {
            "type": "text",
            "result": fallback_answer(question, df, file_name),
        }
