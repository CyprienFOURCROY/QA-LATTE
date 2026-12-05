import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    # Filter households with crh02_1 == 1 (Value) and age >= 18
    df_filtered = df_crh[df_crh["crh02_1"] == 1].merge(
        df_portad[["folio", "edad", "ent"]],
        on="folio",
        how="inner"
    )
    df_filtered = df_filtered[df_filtered["edad"] >= 18]
    # Group by state (ent)
    agg = df_filtered.groupby("ent").agg(
        average_age=("edad", "mean"),
        count=("folio", "count")
    ).reset_index()
    # Filter average_age > 35
    agg = agg[agg["average_age"] > 35]
    # Get top 5 states by average_age descending
    result = agg.sort_values("average_age", ascending=False).head(5).reset_index(drop=True)
    return result.rename(columns={"ent": "state"})