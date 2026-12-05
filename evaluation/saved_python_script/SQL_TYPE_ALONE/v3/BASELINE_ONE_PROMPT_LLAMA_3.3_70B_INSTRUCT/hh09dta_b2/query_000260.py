import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_crh = df_crh[(df_crh['crh02_1'] == 1) & (~df_crh['crh03_2'].isna())]
    average_value = df_crh['crh03_2'].mean()
    return pd.DataFrame({"average_value": [average_value]})