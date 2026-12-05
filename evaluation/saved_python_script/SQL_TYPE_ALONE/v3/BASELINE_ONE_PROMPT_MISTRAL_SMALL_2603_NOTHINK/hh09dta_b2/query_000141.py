import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where crh02_1 is 1 (Value)
    filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Group by 'ent' (state) and aggregate
    grouped = filtered.groupby('ent').agg(
        total_debt=('crh02_2', lambda x: np.nansum(x.fillna(0))),
        count=('crh02_2', 'size')
    ).reset_index()

    # Filter groups with at least 50 households and total debt > 100000
    result = grouped[(grouped['count'] >= 50) & (grouped['total_debt'] > 100000)]

    # Sort by total_debt descending
    result = result.sort_values('total_debt', ascending=False)

    # Select top 10
    result = result.head(10)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'state',
        'total_debt': 'total_debt_pesos',
        'count': 'num_households'
    })

    # Return only the required columns
    return result[['state', 'total_debt_pesos', 'num_households']]