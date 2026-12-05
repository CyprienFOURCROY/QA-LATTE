import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # 1. Filter households where "Value electronic device?" (ah04e_1) is "Yes" (1.0)
    df_ah_filtered = df_ah[df_ah['ah04e_1'] == 1.0].copy()

    # 2. Join with ii_portad to get the State (ent)
    df_merged = pd.merge(df_ah_filtered, df_portad[['folio', 'ent']], on='folio', how='inner')

    # 3. Group by State (ent) and calculate the average 'Value electronic device' (ah04e_1) and count
    results = df_merged.groupby('ent')['ah04e_1'].agg(
        average_value='mean',
        count='count'
    ).reset_index()

    # 4. Filter for states with at least 10 households
    results_filtered = results[results['count'] >= 10]

    # 5. Sort by average value descending and select the top 5
    results_sorted = results_filtered.sort_values(by='average_value', ascending=False).head(5)

    # Prepare the final output format
    output = results_sorted[['ent', 'average_value', 'count']]
    
    return output