import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_inr_filtered = df_inr[df_inr['inr02a'] == 1.0]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_inr_filtered, df_ah, on='folio')

    # Replace missing values in 'ah04e_2' with 0
    df_merged['ah04e_2'] = df_merged['ah04e_2'].fillna(0)

    # Calculate the average of 'ah04e_2'
    average_value = df_merged['ah04e_2'].mean()

    return pd.DataFrame({"average_value": [average_value]})