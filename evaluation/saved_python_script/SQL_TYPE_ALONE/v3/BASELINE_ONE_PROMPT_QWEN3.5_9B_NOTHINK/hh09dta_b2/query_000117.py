import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_su, on='folio', how='inner')
    df_merged = df_merged.merge(df_crh, on='folio', how='inner')

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1
    df_filtered = df_merged[df_merged['crh02_1'] == 1.0]

    # Compute the average of "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # ignoring missing values
    avg_debt = df_filtered['crh02_2'].mean()

    # Filter households where debt value is greater than the average
    df_above_avg = df_filtered[df_filtered['crh02_2'] > avg_debt]

    # Sort by debt value descending and take top 10
    df_top_10 = df_above_avg.nlargest(10, 'crh02_2')

    # Select required columns: Household ID (folio), State (ent), and Debt Value (crh02_2)
    result = df_top_10[['folio', 'ent', 'crh02_2']].copy()
    result.columns = ['Household ID', 'State', 'Last 12 months money value in pesos owed credit/loans']

    return result