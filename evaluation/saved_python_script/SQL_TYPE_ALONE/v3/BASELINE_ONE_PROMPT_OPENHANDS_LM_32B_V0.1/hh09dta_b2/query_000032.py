import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Calculate the average age of households in Oaxaca
    avg_age_oaxaca = oaxaca_households["edad"].mean()

    # Merge tables to get required information
    merged_df = pd.merge(oaxaca_households, df_su, on="folio")
    merged_df = pd.merge(merged_df, df_crh, on="folio")

    # Filter households that use a plot/land for showing/farming/vegetable and have savings in a bank
    filtered_df = merged_df[
        (merged_df["su01"] == 1) & 
        (merged_df["crh01_1b"] == 2)
    ]

    # Filter households with age greater than the average age
    result_df = filtered_df[filtered_df["edad"] > avg_age_oaxaca]

    # Select required columns
    result_df = result_df[["folio", "edad", "ent", "su01", "crh01_1b"]]
    
    # Rename columns for clarity
    result_df.columns = ["Household ID", "Age Interviewed", "State", "HHM use a plot/land for showing/farming/vegetable", "Which type of institution HHM have savings: Bank"]

    return result_df