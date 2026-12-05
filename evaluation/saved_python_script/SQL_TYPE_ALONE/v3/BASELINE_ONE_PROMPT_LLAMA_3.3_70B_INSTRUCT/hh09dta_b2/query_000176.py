import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households with "Total debts + interests" as "Value"
    df_crh_filtered = df_crh[df_crh['crh04_1'] == 1]

    # Merge with ii_portad to get "State"
    df_merged = pd.merge(df_crh_filtered, df_portad, on='folio')

    # Group by "State" and calculate average "Value pesos total debts + interests"
    df_grouped = df_merged.groupby('ent')['crh04_2'].apply(lambda x: x[x.notna()].mean()).reset_index()

    # Filter groups with at least 5 households and average greater than 0
    df_filtered = df_grouped[(df_grouped['crh04_2'] > 0) & (df_merged['ent'].value_counts() >= 5)]

    # Get the top 10 "State" values with the highest average
    df_top_10 = df_filtered.nlargest(10, 'crh04_2')

    # Add the number of households for each "State"
    df_top_10['count'] = df_merged['ent'].value_counts().loc[df_top_10['ent']]

    return df_top_10