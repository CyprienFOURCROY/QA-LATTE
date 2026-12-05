import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    unsafe_mask = (df_portad['ls'].isin(df_crh[df_crh['vlh04'] >= 3].index)) & (df_portad['ls'].isin(df_crh[df_crh['vlh04'] >= 3].index))
    
    # Actually, we need to join on folio first to get the household level data for vlh04
    # But the sample shows 'ls' in portad and 'folio' in crh/vlh. 
    # The question asks about households. So we should filter at the household level.
    # However, the provided tables are individual level (portad) and household level (crh, vlh, etc).
    # The 'folio' is the household ID.
    # We need to filter households based on vlh04.
    
    # Step 1: Filter households in vlh where vlh04 is 3 or 4
    unsafe_hh = df_crh[df_crh['vlh04'] >= 3]
    
    # Step 2: Filter households in crh where "Last 12 months money owed credit/loans" is "Value"
    # crh02_1: 1=Value, 2=Did not incur debts, 8=DK
    debt_hh = unsafe_hh[unsafe_hh['crh02_1'] == 1]
    
    # Step 3: Get the folios of these households
    target_folios = debt_hh['folio'].unique()
    
    # Step 4: Filter portad for these folios
    # Note: portad has 'folio' column
    filtered_portad = df_portad[df_portad['folio'].isin(target_folios)]
    
    # Step 5: Group by 'ent' (State) and calculate average 'edad' (Age Interviewed)
    result = filtered_portad.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']
    
    # Sort by average_age descending and take top 10
    result = result.sort_values('average_age', ascending=False).head(10)
    
    return result