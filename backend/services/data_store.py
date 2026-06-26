import pandas as pd

ORIGINAL_DATAFRAME = None
DATAFRAME = None
FILE_ID = None
FILE_NAME = None
FILE_TYPE = None


def set_dataframe(df: pd.DataFrame, file_id: str, file_name: str = None, file_type: str = None):
    global ORIGINAL_DATAFRAME, DATAFRAME, FILE_ID, FILE_NAME, FILE_TYPE
    DATAFRAME = df
    ORIGINAL_DATAFRAME = df.copy()
    FILE_ID = file_id
    FILE_NAME = file_name
    FILE_TYPE = file_type


def update_dataframe(df: pd.DataFrame):
    global DATAFRAME
    DATAFRAME = df


def get_dataframe():
    return DATAFRAME


def get_original_dataframe():
    return ORIGINAL_DATAFRAME


def get_file_id():
    return FILE_ID


def get_file_name():
    return FILE_NAME


def get_file_type():
    return FILE_TYPE


def reset_to_original():
    global DATAFRAME
    if ORIGINAL_DATAFRAME is not None:
        DATAFRAME = ORIGINAL_DATAFRAME.copy()
