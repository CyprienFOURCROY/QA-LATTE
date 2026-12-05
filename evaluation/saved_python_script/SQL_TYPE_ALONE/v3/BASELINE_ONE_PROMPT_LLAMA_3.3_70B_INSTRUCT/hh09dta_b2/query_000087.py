import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed" over all households
    avg_age = df_portad['edad'].mean()
    filtered_portad = df_portad[df_portad['edad'] > avg_age]

    # Merge filtered_portad with df_nna on 'folio'
    merged_df = pd.merge(filtered_portad, df_nna, on='folio')

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_merged_df = merged_df[merged_df['nna01'] == 1]

    # Calculate the average "Last 12 months number non-ag business owned/shared" ignoring missing values
    avg_nna02 = filtered_merged_df['nna02'].dropna().mean()

    return pd.DataFrame({"average_nna02": [avg_nna02]})