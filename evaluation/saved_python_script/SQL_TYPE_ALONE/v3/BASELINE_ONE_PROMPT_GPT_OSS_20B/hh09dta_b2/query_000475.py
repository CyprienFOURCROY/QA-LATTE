import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    # Filter households where the respondent decides money selling for dairy food
    df_filtered = df_inr[df_inr["inr05a_1"] == 1]
    # Join with portad to get age
    df_joined = df_filtered.merge(df_portad[["folio", "edad"]], on="folio", how="inner")
    # Sort by age descending and take top 13
    result = df_joined.sort_values("edad", ascending=False).head(13)[["folio", "edad"]].reset_index(drop=True)
    return result