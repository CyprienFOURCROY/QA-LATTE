import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Entered force rob in business since 2005" is "No" (3)
    rob_business_no = df_vlh[df_vlh['vlh14a'] == 3.0]

    # Merge with portad to get state information
    merged = pd.merge(rob_business_no, df_portad, on='folio')

    # Count households by state
    state_counts = merged['ent'].value_counts().reset_index()
    state_counts.columns = ['ent', 'total_households']

    # Count households with recorded "Last 12 months number non-ag business owned/shared" (nna02 not null)
    nna_counts = merged[merged['nna02'].notna()].groupby('ent').size().reset_index(name='households_with_nna')
    nna_counts.columns = ['ent', 'households_with_nna']

    # Merge counts
    result = pd.merge(state_counts, nna_counts, on='ent', how='left')
    result['households_with_nna'] = result['households_with_nna'].fillna(0).astype(int)

    # Sort by total_households descending
    result = result.sort_values('total_households', ascending=False)

    return result[['ent', 'households_with_nna', 'total_households']]