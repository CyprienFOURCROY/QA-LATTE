import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1.0
    df_filtered = df_crh[df_crh['crh02_1'] == 1.0].copy()

    # Merge with non-ag business data
    df_merged = df_filtered.merge(df_nna, on='folio', how='inner')

    # Calculate average of "Last 12 months number non-ag business owned/shared" (nna02)
    # ignoring missing values
    avg_nna02 = df_merged['nna02'].mean()

    # Filter households where nna02 > average
    df_above_avg = df_merged[df_merged['nna02'] > avg_nna02]

    # Sort by nna02 descending and take top 2
    df_top2 = df_above_avg.nlargest(2, 'nna02')

    # Merge with government help data
    # "Last 12 months received Other Government Help?" corresponds to in03c_1
    df_final = df_top2.merge(df_in[['folio', 'in03c_1']], on='folio', how='inner')

    # Select required columns
    result = df_final[['folio', 'crh02_1', 'nna02', 'in03c_1']].copy()
    result.columns = ['Household ID', 'Last 12 months money owed credit/loans', 'Last 12 months number non-ag business owned/shared', 'Last 12 months received Other Government Help?']

    return result