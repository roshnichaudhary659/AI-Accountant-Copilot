import json

from services.utils.dataset_utils import dataset_summary

from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense
from services.analytics.profit import net_profit

def build_context(df, file_name):
    return {
        "dataset": dataset_summary(df, file_name),
        "revenue": total_revenue(df),
        "expense": total_expense(df),
        "profit": net_profit(df),
    }


def build_context_text(df, file_name):
    return json.dumps(
        build_context(df, file_name),
        indent=2,
        default=str,
    )