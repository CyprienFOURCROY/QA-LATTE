import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where the answer to "Value electronic device?" is "Yes"
    df_ah_filtered = df_ah[df_ah['ah04e_1'] == 1.0]

    # Merge with ii_portad to get the state
    df_merged = pd.merge(df_ah_filtered, df_portad, on='folio')

    # Group by state and calculate the average value of electronic devices
    df_grouped = df_merged.groupby('ent')['ah04e_2'].agg(['mean', 'count']).reset_index()

    # Filter states with at least 10 households
    df_grouped = df_grouped[df_grouped['count'] >= 10]

    # Sort by average value in descending order and get the top 5 states
    df_sorted = df_grouped.sort_values(by='mean', ascending=False).head(5)

    # Rename columns
    df_sorted = df_sorted.rename(columns={'ent': 'State', 'mean': 'Average Value', 'count': 'Number of Households'})

    return df_sorted