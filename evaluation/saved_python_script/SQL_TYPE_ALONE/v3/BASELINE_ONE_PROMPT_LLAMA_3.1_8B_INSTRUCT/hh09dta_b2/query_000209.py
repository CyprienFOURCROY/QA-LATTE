import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle = df_ah[(df_ah["ah03d"] == 1) & (~df_ah["ah03d"].isnull())]

    # Merge with ii_in to get the "Value living house" column
    df_motor_vehicle = pd.merge(df_motor_vehicle, df_in, on="folio")

    # Filter out rows with missing "Value living house" values
    df_motor_vehicle = df_motor_vehicle[~df_motor_vehicle["ah04a_2"].isnull()]

    # Group by "State" and calculate the average "Value living house"
    df_avg_value = df_motor_vehicle.groupby("ent")["ah04a_2"].mean().reset_index()

    # Sort by average value in descending order and select the top 5
    df_avg_value = df_avg_value.sort_values(by="ah04a_2", ascending=False).head(5)

    return df_avg_value