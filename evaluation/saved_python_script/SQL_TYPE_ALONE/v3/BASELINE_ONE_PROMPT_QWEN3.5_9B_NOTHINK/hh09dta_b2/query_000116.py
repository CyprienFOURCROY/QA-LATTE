import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_su, on='folio', how='inner')
    df = df.merge(df_nna, on='folio', how='inner')

    # Filter conditions
    # 1. "HHM use a plot/land for showing/farming/vegetable" is "Yes" -> su01 == 1
    # 2. "HHM owns/shares non-ag business" is "No" -> nna01 == 2
    mask = (df['su01'] == 1) & (df['nna01'] == 2)
    df_filtered = df[mask]

    # Group by 'ent' (State)
    grouped = df_filtered.groupby('ent')

    # Calculate average 'Expense in workers' (su237) and count
    # Ignoring missing values is default behavior for mean()
    results = grouped.agg(
        avg_workers=('su237', 'mean'),
        count=('su237', 'count')
    ).reset_index()

    # Filter results: avg_workers >= 2000 and count >= 50
    results = results[(results['avg_workers'] >= 2000) & (results['count'] >= 50)]

    # Sort by average "Expense in workers" descending
    results = results.sort_values(by='avg_workers', ascending=False)

    # Select and rename columns for final output
    final_df = results[['ent', 'avg_workers', 'count']].copy()
    final_df.columns = ['State', 'average_expense_workers', 'household_count']

    return final_df