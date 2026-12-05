import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    filtered_crh = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(filtered_crh, df_portad, on='folio')

    # Calculate average "Last 12 months money value in pesos owed credit/loans" (crh02_2) by state
    result = merged.groupby('ent').agg(
        avg_debt=('crh02_2', lambda x: x.dropna().mean()),
        count=('crh02_2', 'count')
    ).reset_index()

    # Filter states with average debt >= 2000
    result = result[result['avg_debt'] >= 2000]

    # Sort by average debt descending and take top 5
    result = result.sort_values('avg_debt', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={
        'ent': 'State',
        'avg_debt': 'Average Debt',
        'count': 'Number of Households'
    })

    # Reorder columns
    result = result[['State', 'Average Debt', 'Number of Households']]

    return result