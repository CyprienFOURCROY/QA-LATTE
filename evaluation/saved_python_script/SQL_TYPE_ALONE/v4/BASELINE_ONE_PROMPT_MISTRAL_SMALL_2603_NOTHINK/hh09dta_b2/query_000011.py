import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    households_with_credit = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with nna table to get non-ag business info
    merged = pd.merge(households_with_credit, df_nna, on='folio', how='inner')

    # Calculate average of nna02 (Last 12 months number non-ag business owned/shared)
    avg_nna02 = merged['nna02'].mean()

    # Filter households where nna02 > average
    filtered = merged[merged['nna02'] > avg_nna02]

    # Get top 2 households with highest nna02
    top2 = filtered.nlargest(2, 'nna02')

    # Merge with ii_in to get "Last 12 months received Other Government Help?" (in03c_1)
    result = pd.merge(top2, df_in[['folio', 'in03c_1']], on='folio', how='left')

    # Select required columns
    result = result[['folio', 'crh02_1', 'nna02', 'in03c_1']]

    # Rename columns for clarity
    result = result.rename(columns={
        'folio': 'Household ID',
        'crh02_1': 'Last 12 months money owed credit/loans',
        'nna02': 'Last 12 months number non-ag business owned/shared',
        'in03c_1': 'Last 12 months received Other Government Help?'
    })

    return result