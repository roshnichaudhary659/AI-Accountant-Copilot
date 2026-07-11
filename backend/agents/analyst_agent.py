import json
import traceback
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from core.config import MODEL_NAME, OLLAMA_BASE_URL
from agents.tool_router import detect_tool
from services.context_builder import build_context_text
from services.finance_engine import run_calculation
from services.utils.dataset_utils import dataset_summary
from services.charts.revenue_chart import revenue_chart
from services.charts.expense_chart import expense_chart
from services.charts.profit_chart import profit_chart


llm = ChatOllama(
    model=MODEL_NAME,
    base_url=OLLAMA_BASE_URL,
    format="json",
    sync_client_kwargs={"timeout": 8},
)

prompt = ChatPromptTemplate.from_template("""
You are an expert AI Accountant Copilot for accountants, auditors, CFOs, controllers, and banking professionals.

Dataset Information
-------------------
File Name: {file_name}

Columns:
{columns}

Dataset Profile:
- Rows: {rows}
- Numeric Columns: {numeric_columns}

Dataset Summary:
{summary}

Dataset Sample (first few rows for reference only):
{sample}

User Question:
{question}

Instructions:
- Always answer using the uploaded dataset.
- Use accounting and financial terminology where appropriate.
- Use the Dataset Summary to explain the overall dataset.
- Use the Dataset Sample only to understand the data structure or answer row-level questions.
- If the user asks to describe, summarize, or explain the dataset, provide:
  * what the dataset represents
  * number of rows and columns
  * important financial columns
  * data quality observations (missing values, duplicates if available)
  * possible accounting or business use cases
- Do NOT describe individual rows unless the user explicitly asks.
- When calculations are requested, explain them clearly.
- If audit, fraud, compliance, or financial risks are relevant, mention them.

Return ONLY valid JSON:

{{
  "type": "text | table | chart",
  "result": "your answer"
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

def build_finance_prompt(question, analysis):
    return f"""
You are a Senior Financial Analyst and CFO advisor.

The following values were already calculated by the analytics engine.

DO NOT recalculate anything.
DO NOT estimate values.
DO NOT explain the calculation process unless asked.

Use the numbers exactly as provided.

Question:
{question}

Calculated Analysis:

{analysis}

Write a professional response suitable for:
- CFO
- Accountant
- Auditor
- Banking Officer

Be concise but insightful.
"""
def ask_agent(metadata, question: str, df, file_name: str = "uploaded file"):
    numeric_columns = list(df.select_dtypes(include="number").columns)
    
    tool = detect_tool(question)
    print("=" * 50)
    print("Question:", question)
    print("Detected tool:", tool)
    print("=" * 50)
    if tool == "summary":
        summary = dataset_summary(df, file_name)

        return {
            "type": "text",
            "result": (
                f"Dataset **{summary['file_name']}** contains "
                f"{summary['rows']:,} rows and "
                f"{summary['columns']} columns.\n\n"
                f"It includes {len(summary['numeric_columns'])} numeric columns "
                f"and {len(summary['categorical_columns'])} categorical columns.\n\n"
                f"Missing values: {summary['missing_values']}\n"
                f"Duplicate rows: {summary['duplicate_rows']}."
            ),
        }
    
    # if tool == "monthly_revenue":
    #     return {
    #         "type": "chart",
    #         "result": revenue_chart(df),
    #     }

    # if tool == "monthly_revenue":
    #     print(">>> MONTHLY REVENUE CHART <<<")
    #     print(revenue_chart(df))
    #     return {
    #         "type": "chart",
    #         "result": revenue_chart(df),
    #     }
    
    if tool == "monthly_revenue":
        print("========== MONTHLY REVENUE ==========")
        chart = revenue_chart(df)
        print(chart)

        return {
            "type": "chart",
            "result": chart,
        }

    if tool == "monthly_expense":
        return {
            "type": "chart",
            "result": expense_chart(df),
        }

    if tool == "monthly_profit":
        return {
            "type": "chart",
            "result": profit_chart(df),
        }
        
    calculation_tools = {
            "total_revenue",
            "total_expense",
            "net_profit",
            "profit_loss",
            "trial_balance",
            "balance_sheet",
            "cash_flow",
            "audit_summary",
            "suspicious_transactions",
            "weekend_transactions",
            "missing_descriptions",
            "kpis",
            "variance",
            "cfo_report",
            "fraud_score",
            "high_value_transactions",
            "duplicate_payments",
            "unusual_transactions",
            "risk_summary",
    }

    if tool in calculation_tools:
        print("Running calculation:", tool)

        result = run_calculation(tool, df)
       
        print("Calculation result:")

        print(result)
        print(type(result))

        if result is None:
            return {
                "type": "text",
                "result": f"Unable to calculate {tool.replace('_', ' ')} from this dataset.",
            }
        if tool in {
            "trial_balance",
            "balance_sheet",
            "cash_flow",
            "high_value_transactions",
            "duplicate_payments",
            "unusual_transactions",
            "suspicious_transactions",
            "weekend_transactions",
            "missing_descriptions",
        }:
            return {
                "type": "table",
                "result": result,
            }
        
        if tool in {
            "audit_summary",
            "risk_summary",
            "fraud_score",
            "kpis",
            "variance",
            "cfo_report",
            "profit_loss",
        }:
            return {
                "type": "report",
                "result": result,
            }

        response = llm.invoke(
            build_finance_prompt(
                question,
                json.dumps(result, indent=2, default=str),
            )
        )

        return {
            "type": "text",
            "result": response.content.strip(),
        }

    try:
        context = build_context_text(df, file_name)

        response = chain.invoke({
            "columns": metadata["columns"],
            "rows": len(df),
            "numeric_columns": ", ".join(numeric_columns) or "none",
            "file_name": file_name,
            "question": question,
            "summary": context,
            "sample": df.head(8).to_csv(index=False),
        })

        content = response.content.strip()

        try:
            parsed = json.loads(content)

            if isinstance(parsed, dict) and "type" in parsed and "result" in parsed:
                return parsed
            
        except json.JSONDecodeError:
            return {
                "type": "text", 
                "result": content,
            }
        return {
            "type": "text",
            "result": content,
        }
    
    except Exception as exc:
        print("========== OLLAMA ERROR ==========")
        traceback.print_exc()
        print("==================================")
        return {
            "type": "text",
            "result": fallback_answer(question, df, file_name),
        }
