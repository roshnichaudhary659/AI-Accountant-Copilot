from services.data_store import get_dataframe

def pandas_tool(query: str):
    df = get_dataframe()

    try:
        result = eval(query, {"df": df})
        return str(result)
    except Exception as e:
        return f"Error: {str(e)}"