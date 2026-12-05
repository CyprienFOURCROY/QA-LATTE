import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge tables on 'folio' and 'ls'
    merged = pd.merge(df_portad, df_in, on="folio", how="inner")
    merged = pd.merge(merged, df_ah, on=["folio", "ls"], how="inner")

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    motor_vehicle_owners = merged[merged["ah03d"] == 1.0]

    # Filter for rows where ah04a_1 is 1 (value living house is known)
    valid_values = motor_vehicle_owners[motor_vehicle_owners["ah04a_1"] == 1.0]

    # Group by 'ent' (state) and calculate mean of 'ah04a_2' (value living house)
    grouped = valid_values.groupby("ent")["ah04a_2"].mean().reset_index()

    # Sort by average value descending and take top 5
    top5 = grouped.sort_values("ah04a_2", ascending=False).head(5)

    # Rename columns for clarity
    result = top5.rename(columns={"ent": "state", "ah04a_2": "average_value"})

    return result