import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Filter households with age > 60
    df_filtered = df_portad[df_portad["edad"] > 60]
    # Keep unique households
    df_unique = df_filtered.drop_duplicates(subset="folio", keep="first")
    # Merge with vlh on folio
    df_merged = pd.merge(df_unique, df_vlh[["folio", "vlh18"]], on="folio", how="inner")
    # Group by state (ent)
    agg = (
        df_merged.groupby("ent")
        .agg(
            Average_Total_Times_Entered_Rob=("vlh18", "mean"),
            Average_Age_Interviewed=("edad", "mean"),
            Number_of_Households=("folio", "count")
        )
        .reset_index()
    )
    # Sort by average total times descending and take top 3
    result = agg.sort_values(
        by="Average_Total_Times_Entered_Rob", ascending=False
    ).head(3)
    # Rename columns to match requested output
    result = result.rename(
        columns={
            "ent": "State",
            "Average_Total_Times_Entered_Rob": "Average_Total_Times_Entered_Rob",
            "Average_Age_Interviewed": "Average_Age_Interviewed",
            "Number_of_Households": "Number_of_Households",
        }
    )
    return result.reset_index(drop=True)