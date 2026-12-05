import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    merged = df_portad.merge(df_crh, on="folio", how="inner")
    filtered = merged[merged["crh03_1"] == 1].copy()
    filtered["crh03_2"] = filtered["crh03_2"].fillna(0)
    grouped = (
        filtered.groupby("ent")
        .agg(
            TotalPaid=pd.NamedAgg(column="crh03_2", aggfunc="sum"),
            HouseholdCount=pd.NamedAgg(column="folio", aggfunc="count"),
        )
        .reset_index()
    )
    result = (
        grouped[grouped["TotalPaid"] >= 50000]
        .sort_values("TotalPaid", ascending=False)
        .head(5)
        .rename(columns={"ent": "State"})
    )
    return result