import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_crh, on="folio", how="inner")
    df_filtered = df[df["crh04_1"] == 1]
    agg = (
        df_filtered.groupby("ent")
        .agg(
            household_count=("folio", "count"),
            average_crh04_2=("crh04_2", "mean")
        )
        .reset_index()
    )
    agg = agg[(agg["average_crh04_2"] > 0) & (agg["household_count"] >= 5)]
    agg = agg.sort_values("average_crh04_2", ascending=False).head(10)
    return agg.rename(columns={"ent": "State"})