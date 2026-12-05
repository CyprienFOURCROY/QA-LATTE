import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]

    # Filter households where crh02_1 is 1 (Value)
    filtered_su = df_su[df_su['crh02_1'] == 1.0]

    # Calculate average of crh02_2 (Last 12 months money value in pesos owed credit/loans)
    avg_value = filtered_su['crh02_2'].mean()

    # Filter households with crh02_2 > average
    above_avg = filtered_su[filtered_su['crh02_2'] > avg_value]

    # Sort by crh02_2 descending and take top 10
    top_10 = above_avg.sort_values('crh02_2', ascending=False).head(10)

    # Merge with ii_portad to get state information
    result = top_10.merge(df_portad[['folio', 'ent']], on='folio', how='left')

    # Select required columns and rename
    result = result[['folio', 'ent', 'crh02_2']].rename(columns={
        'folio': 'Household ID',
        'ent': 'State',
        'crh02_2': 'Last 12 months money value in pesos owed credit/loans'
    })

    return result