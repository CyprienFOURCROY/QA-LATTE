import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    mask = df_crh["crh04_1"] == 1
    avg = df_crh.loc[mask, "crh04_2"].mean()
    return pd.DataFrame({"average_value_pesos_total_debts_interests": [avg]})