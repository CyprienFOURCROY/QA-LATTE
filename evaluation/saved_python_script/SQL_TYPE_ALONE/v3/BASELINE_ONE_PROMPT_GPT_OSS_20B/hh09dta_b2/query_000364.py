import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    merged = df_crh.merge(df_portad, on="folio", how="inner")
    filtered = merged[merged["crh02_1"] == 1]
    if filtered.empty:
        max_val = np.nan
    else:
        mean_by_state = filtered.groupby("ent")["crh02_2"].mean()
        max_val = mean_by_state.max()
    return pd.DataFrame({"max_average_value": [max_val]})