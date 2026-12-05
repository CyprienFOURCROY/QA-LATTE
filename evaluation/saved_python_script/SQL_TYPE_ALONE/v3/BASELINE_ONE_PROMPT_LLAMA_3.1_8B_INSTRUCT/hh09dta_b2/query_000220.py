import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households where HHM owns motor vehicle and knows a family/friend who has been robbed house/business in the last 5 years
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_vlh["vlh08a"] == 1)]

    # Count the number of households
    count = filtered_df.shape[0]

    return pd.DataFrame({"total_households": [count]})