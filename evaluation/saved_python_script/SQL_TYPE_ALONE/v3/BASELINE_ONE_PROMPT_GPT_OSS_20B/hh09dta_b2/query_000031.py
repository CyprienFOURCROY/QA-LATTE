import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = pd.merge(df_portad, df_vlh, on="folio", how="inner")
    agg = df.groupby("ent").agg(
        avg_vlh18a=("vlh18a", "mean"),
        avg_age=("edad", "mean"),
        num_households=("folio", "nunique")
    ).reset_index()
    agg = agg[agg["avg_vlh18a"] > 0.05]
    agg = agg.sort_values("avg_vlh18a", ascending=False)
    agg = agg.rename(columns={
        "ent": "State",
        "avg_vlh18a": "Average_Total_Times_Entered_Rob_Since_2005",
        "avg_age": "Average_Age_Interviewed",
        "num_households": "Number_of_Households"
    })
    return agg