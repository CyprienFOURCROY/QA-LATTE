import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Compute average age for households where HHM owns motor vehicle is "No"
    avg_age_no_motor_vehicle = df_portad[df_portad["ah03d"] == 3]["edad"].mean()

    # Filter households where HHM owns motor vehicle is "Yes" and Last 12 months money owed credit/loans is "Value"
    filtered_df = df_in[(df_in["ah03d"] == 1) & (df_crh["crh02_1"] == 1)]

    # Filter households where Age Interviewed is greater than the average age for households where HHM owns motor vehicle is "No"
    filtered_df = filtered_df[filtered_df["edad"] > avg_age_no_motor_vehicle]

    # Return the count of households that meet the conditions
    return pd.DataFrame({"count": [filtered_df.shape[0]]})