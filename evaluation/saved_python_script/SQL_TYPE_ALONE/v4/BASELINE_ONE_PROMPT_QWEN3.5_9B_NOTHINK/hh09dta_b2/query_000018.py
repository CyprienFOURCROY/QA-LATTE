import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell furniture" is "Yes"
    # Column: inr02g
    mask_furniture = df_inr["inr02g"] == 1.0
    df_furniture = df_inr[mask_furniture]

    # Compute average "Age Interviewed" (edad) for these households
    avg_age_furniture = df_portad.loc[df_portad["folio"].isin(df_furniture["folio"]), "edad"].mean()

    # Filter households where "District gather gangs/factions?" is "Yes"
    # Column: vlh01b
    mask_gangs = df_vlh["vlh01b"] == 1.0
    df_gangs = df_vlh[mask_gangs]

    # Merge with portad to get age
    df_merged = df_gangs.merge(df_portad, on="folio", how="inner")

    # Filter where Age Interviewed > average computed above
    df_filtered = df_merged[df_merged["edad"] > avg_age_furniture]

    # Sort by Age Interviewed descending and take top 4
    df_top4 = df_filtered.sort_values(by="edad", ascending=False).head(4)

    # Select required columns
    result = df_top4[["folio", "edad", "vlh01b", "inr02g"]]
    result.columns = ["Household ID", "Age Interviewed", "District gather gangs/factions?", "Last 12 months HHM produce/sell furniture"]

    return result