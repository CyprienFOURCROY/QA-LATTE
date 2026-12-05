import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_value = df_crh[df_crh["crh03_1"] == 1]

    # Filter households whose "HHM owns motor vehicle?" is "Yes"
    df_ah_motor_vehicle = df_ah[df_ah["ah03d"] == 1]

    # Merge the three filtered DataFrames
    df_merged = pd.merge(df_portad_oaxaca, df_crh_value, on="folio")
    df_merged = pd.merge(df_merged, df_ah_motor_vehicle, on="folio")

    # Select the "Value money paid in pesos last 12 months" column and ignore missing values
    df_merged = df_merged[["crh03_2"]].dropna()

    # Calculate the average of the "Value money paid in pesos last 12 months" column
    avg_value = df_merged["crh03_2"].mean()

    # Return the average as a one-row DataFrame
    return pd.DataFrame({"average_value": [avg_value]})