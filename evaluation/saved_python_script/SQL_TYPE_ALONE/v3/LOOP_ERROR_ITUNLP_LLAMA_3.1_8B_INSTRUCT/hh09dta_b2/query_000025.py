import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_ah"]  # Corrected table name

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle = df_in[df_in["ah03d"] == 1]

    # Merge with ii_portad to get Age Interviewed
    df_motor_vehicle = pd.merge(df_motor_vehicle, df_portad, on="folio")

    # Group by State and calculate average Age Interviewed
    df_avg_age = df_motor_vehicle.groupby("ent")["edad"].mean().reset_index()

    # Sort by average Age Interviewed in descending order and select top 5
    df_avg_age = df_avg_age.sort_values("edad", ascending=False).head(5)

    return df_avg_age