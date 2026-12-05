import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20].copy()

    # Calculate average age over ALL Oaxaca households (before other filters)
    avg_age_oaxaca = df_oaxaca["edad"].mean()

    # Merge with su and crh tables on folio
    df_merged = df_oaxaca.merge(df_su, on="folio", how="inner")
    df_merged = df_merged.merge(df_crh, on="folio", how="inner")

    # Filter for su01 == 1 (Yes)
    df_su_yes = df_merged[df_merged["su01"] == 1.0]

    # Filter for crh01_1b == 2 (Bank)
    df_bank = df_su_yes[df_su_yes["crh01_1b"] == 2.0]

    # Filter for age > average age calculated earlier
    df_final = df_bank[df_final["edad"] > avg_age_oaxaca]

    # Select required columns
    result = df_final[["folio", "edad", "ent", "su01", "crh01_1b"]].copy()

    # Rename columns to match the requested output names
    result = result.rename(columns={
        "folio": "Household ID",
        "edad": "Age Interviewed",
        "ent": "State",
        "su01": "HHM use a plot/land for showing/farming/vegetable",
        "crh01_1b": "Which type of institution HHM have savings: Bank"
    })

    return result