import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle = df_ah[df_ah["ah03d"] == 1]

    # Merge with ii_portad to get Age Interviewed
    df_motor_vehicle = pd.merge(df_motor_vehicle, df_portad, on=["folio", "ls"])

    # Group by State and count the number of households
    df_state_counts = df_motor_vehicle.groupby("ent")["folio"].count().reset_index()

    # Filter states with at least 5 households
    df_state_counts = df_state_counts[df_state_counts["folio"] >= 5]

    # Group by State and calculate the average Age Interviewed
    df_state_averages = df_motor_vehicle.groupby("ent")["edad"].mean().reset_index()

    # Merge the two dataframes
    df_state_averages = pd.merge(df_state_averages, df_state_counts, on="ent")

    # Sort by average Age Interviewed in descending order and select the top 5
    df_state_averages = df_state_averages.sort_values(by="edad", ascending=False).head(5)

    # Return the result
    return df_state_averages