import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1]

    # Filter households for which the answer to "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    df_se_filtered = df_se[df_se["se01b"] == 1]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_ah_filtered, df_se_filtered, on='folio', how='inner')

    # Compute the average "Value motor vehicle" (ignoring missing values)
    avg_value_motor_vehicle = df_merged["ah04d_2"].dropna().mean()

    # Filter households whose "Value motor vehicle" is less than the average
    df_result = df_merged[df_merged["ah04d_2"] < avg_value_motor_vehicle]

    return df_result