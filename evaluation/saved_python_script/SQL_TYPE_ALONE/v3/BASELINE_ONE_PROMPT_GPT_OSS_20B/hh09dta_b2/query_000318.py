import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    df = df_portad.merge(df_crh, on="folio", how="inner").merge(df_ah, on="folio", how="inner")
    df_filtered = df[(df["crh02_1"] == 1) & (df["ah03a"] == 1) & (df["crh04_2"] > 0)]
    if df_filtered.empty:
        return pd.DataFrame(columns=["ent", "average_value_pesos_total_debts_interests"])
    state_avg = df_filtered.groupby("ent")["crh04_2"].mean()
    overall_avg = df[df["crh04_2"] > 0]["crh04_2"].mean()
    state_avg = state_avg[state_avg > overall_avg]
    return pd.DataFrame({"ent": state_avg.index, "average_value_pesos_total_debts_interests": state_avg.values})