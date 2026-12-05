import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_crh = df_crh[df_crh['crh04_1'] == 1]
    average_debts = df_crh['crh04_2'].mean(skipna=True)
    return pd.DataFrame({"average_debts": [average_debts]})