import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter for Oaxaca (ent=20) and Age >= 18
    df_portad_filtered = df_portad[(df_portad['ent'] == 20) & (df_portad['edad'] >= 18)]

    # Filter for nna01 == 2 (No)
    df_nna_no = df_nna[df_nna['nna01'] == 2]

    # Filter for nna01 == 1 (Yes) for average calculation
    df_nna_yes = df_nna[df_nna['nna01'] == 1]

    # Merge portad and nna_no to get the target households (individual level initially)
    df_target = df_portad_filtered.merge(df_nna_no, on='folio', how='inner')

    # Merge portad and nna_yes to get the households for average calculation
    df_avg_base = df_portad_filtered.merge(df_nna_yes, on='folio', how='inner')
    
    # Deduplicate to ensure average is over households, not individuals
    df_avg_base = df_avg_base.drop_duplicates(subset=['folio'])

    # Merge vlh with avg_base to get vlh18a values for the average calculation
    df_vlh_avg = df_avg_base.merge(df_vlh, on='folio', how='inner')

    # Calculate average vlh18a ignoring NaNs
    avg_vlh18a = df_vlh_avg['vlh18a'].mean()

    # Merge target with vlh to get vlh18a for filtering
    df_target_vlh = df_target.merge(df_vlh, on='folio', how='inner')
    
    # Deduplicate to ensure we work with households
    df_target_vlh = df_target_vlh.drop_duplicates(subset=['folio'])

    # Filter target households where vlh18a >= avg
    df_filtered = df_target_vlh[df_target_vlh['vlh18a'] >= avg_vlh18a]

    # Sort by vlh18a descending and take top 50 households
    df_result = df_filtered.sort_values('vlh18a', ascending=False).head(50)

    # Select and rename columns
    df_result = df_result[['folio', 'vlh18a', 'nna01']].copy()
    df_result.columns = ['Household ID', 'Total times entered rob house/business/parcel since 2005', 'HHM owns/shares non-ag business']

    return df_result