import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca households
    oaxaca_portad = df_portad[df_portad["ent"] == 20]
    
    # Merge with asset and violence data
    # First merge portad with ah on folio and ls
    merged_ah = oaxaca_portad.merge(df_ah, on=["folio", "ls"], how="inner")
    
    # Then merge with vlh on folio and ls
    merged_vlh = merged_ah.merge(df_vlh, on=["folio", "ls"], how="inner")

    # Calculate average of "Total times entered rob house/business/parcel" (vlh18)
    # ignoring missing values
    avg_rob = merged_vlh["vlh18"].mean()

    # Filter households where vlh18 > avg_rob
    filtered_df = merged_vlh[merged_vlh["vlh18"] > avg_rob]

    # Select required columns
    # Household ID: folio
    # State: ent (mapped to name)
    # Age Interviewed: edad
    # Total times entered rob house/business/parcel: vlh18
    # Feel safe at home?: vlh04

    result_df = filtered_df[[
        "folio", 
        "ent", 
        "edad", 
        "vlh18", 
        "vlh04"
    ]].copy()

    # Map state code to name
    result_df["State"] = result_df["ent"].map(state_map)
    
    # Drop the numeric ent column
    result_df = result_df.drop(columns=["ent"])

    # Rename columns to match request
    result_df = result_df.rename(columns={
        "folio": "Household ID",
        "edad": "Age Interviewed",
        "vlh18": "Total times entered rob house/business/parcel",
        "vlh04": "Feel safe at home?"
    })

    return result_df