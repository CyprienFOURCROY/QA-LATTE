import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Step 1 & 2: Filter based on conditions
    # HHM use a plot/land for showing/farming/vegetable is "Yes" (su01 = 1)
    df_su_filtered = df_su[df_su['su01'] == 1]

    # HHM owns/shares non-ag business is "No" (nna01 = 2)
    df_nna_filtered = df_nna[df_nna['nna01'] == 2]

    # Step 3: Join the filtered datasets
    merged_df = pd.merge(df_portad, df_su_filtered, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_nna_filtered, on='folio', how='inner')

    # Step 5 & 6: Calculate average expense in workers and count per State
    # We calculate the mean of 'su237' (Expense in workers) and count the households ('folio')
    agg_df = merged_df.groupby('ent').agg(
        avg_expense=('su237', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Step 7: Apply final filtering criteria
    # Average "Expense in workers" is at least 2000
    agg_df = agg_df[agg_df['avg_expense'] >= 2000]
    # With at least 50 such households
    agg_df = agg_df[agg_df['count'] >= 50]

    # Step 8: List them from the highest to the lowest average "Expense in workers"
    result = agg_df.sort_values(by='avg_expense', ascending=False)

    return result