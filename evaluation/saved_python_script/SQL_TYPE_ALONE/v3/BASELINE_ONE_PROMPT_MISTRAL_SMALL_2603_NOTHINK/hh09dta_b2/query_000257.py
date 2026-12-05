import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Filter households that use a plot/land for showing/farming/vegetable (su01 == 1)
    su_yes = df_su[df_su['su01'] == 1.0]

    # Calculate average expense in chemical fertilizer for these households
    avg_fertilizer = su_yes['su231'].mean()

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get folio (household ID)
    nna_yes = nna_yes.merge(df_portad[['folio']], on='folio', how='inner')

    # Merge with su to get expense in chemical fertilizer
    merged = nna_yes.merge(df_su[['folio', 'su231']], on='folio', how='inner')

    # Filter households with expense in chemical fertilizer > average
    filtered = merged[merged['su231'] > avg_fertilizer]

    # Sort by expense in chemical fertilizer descending and take top 5
    top5 = filtered.sort_values('su231', ascending=False).head(5)

    # Select required columns and rename for output
    result = top5[['folio', 'nna02', 'su231']].rename(columns={
        'folio': 'Household ID',
        'nna02': 'Last 12 months number non-ag business owned/shared',
        'su231': 'Expense in chemical fertilizer'
    })

    return result