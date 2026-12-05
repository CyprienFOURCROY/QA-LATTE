import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    mask = df_crh["crh02_1"] == 1
    avg_value = df_crh.loc[mask, "crh03_2"].mean()
    return pd.DataFrame({"average_value_money_paid": [avg_value]})