import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # 1. Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 = 1)
    df_nna_yes = df_nna[df_nna['nna01'] == 1]

    # 2. Merge with ii_portad to get the State (ent)
    df_merged = pd.merge(df_nna_yes, df_portad[['folio', 'ent']], on='folio', how='inner')

    # 3. Merge with ii_in to get the income data (in02a10)
    df_final = pd.merge(df_merged, df_in[['folio', 'in02a10']], on='folio', how='inner')

    # 4. Handle missing values in 'in02a10' (missing values count as 0)
    df_final['in02a10'] = df_final['in02a10'].fillna(0)

    # 5. Group by State ('ent') and aggregate
    aggregation = df_final.groupby('ent').agg(
        total_amount=('in02a10', 'sum'),
        household_count=('folio', 'count')
    ).reset_index()

    # 6. Filter results: Only include those whose total amount is at least 10000
    df_filtered = aggregation[aggregation['total_amount'] >= 10000].copy()

    # 7. Sort the results from the highest to the lowest total amount
    df_result = df_filtered.sort_values(by='total_amount', ascending=False)

    return df_result