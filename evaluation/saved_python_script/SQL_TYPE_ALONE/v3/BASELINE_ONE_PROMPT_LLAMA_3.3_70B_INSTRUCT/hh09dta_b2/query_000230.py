import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Merge tables
    df = pd.merge(df_ah, df_in, on='folio')
    df = pd.merge(df, df_portad, on='folio')

    # Filter households
    df_filtered = df[(df['ah03d'] == 1) & (df['in02a10'] > 0)]

    # Group by state and calculate average age and total amount
    df_grouped = df_filtered.groupby('ent')[['edad', 'in02a10']].agg({'edad': 'mean', 'in02a10': 'sum'}).reset_index()

    # Sort by average age in descending order and select top 5
    df_sorted = df_grouped.sort_values(by='edad', ascending=False).head(5)

    return df_sorted