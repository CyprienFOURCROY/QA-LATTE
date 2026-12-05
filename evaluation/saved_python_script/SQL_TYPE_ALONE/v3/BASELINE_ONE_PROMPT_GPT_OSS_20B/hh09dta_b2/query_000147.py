import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Merge on household ID
    df = pd.merge(df_portad, df_vlh, on="folio", how="inner")
    # Compute average of vlh18 for households with vlh18 > 0
    avg_vlh18 = df.loc[df["vlh18"] > 0, "vlh18"].mean()
    # Filter households with entered force rob in HH: Yes, into the dwelling you currently live in (vlh12a == 1)
    # and total times entered rob > average
    filtered = df[(df["vlh12a"] == 1) & (df["vlh18"] > avg_vlh18)]
    # Sort by total times entered rob descending and take top 5
    result = filtered.sort_values(by="vlh18", ascending=False).head(5)
    # Select required columns
    result = result[["folio", "vlh12a", "vlh18", "ent", "edad"]]
    # Rename columns to match requested names
    result = result.rename(columns={
        "folio": "Household ID",
        "vlh12a": "Entered force rob in HH: Yes, into the dwelling you currently live in",
        "vlh18": "Total times entered rob house/business/parcel",
        "ent": "State",
        "edad": "Age Interviewed"
    })
    return result