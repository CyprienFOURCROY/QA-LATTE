import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households where "Parcels/Owned Land" is "Yes" (su021 == 1)
    # and "House security system" is "Yes" (vlh07c == 1)
    # Note: The schema shows these columns exist and are float32.
    # We assume 1 represents "Yes" based on the enriched text description.
    mask = (df_su['su021'] == 1.0) & (df_vlh['vlh07c'] == 1.0)
    
    # Merge the relevant tables on 'folio'
    # We need: folio, su021, vlh07c, in01c_2 (firing liquidation), crh04_2 (total debts)
    df_merged = df_su[mask].merge(
        df_vlh[mask], on='folio', how='inner'
    ).merge(
        df_in, on='folio', how='inner'
    ).merge(
        df_crh, on='folio', how='inner'
    )

    # Extract the specific columns
    # "Parcels/Owned Land" -> su021
    # "House security system" -> vlh07c
    # "Value pesos total debts + interests" -> crh04_2
    # "Last 12 months amount received firing liquidation?" -> in01c_2
    
    df_filtered = df_merged[['folio', 'su021', 'vlh07c', 'in01c_2', 'crh04_2']].copy()
    
    # Compute the average of "Value pesos total debts + interests" ignoring missing values
    avg_debts = df_filtered['crh04_2'].mean()
    
    # Filter households where debts >= average
    df_filtered = df_filtered[df_filtered['crh04_2'] >= avg_debts]
    
    # Sort by "Value pesos total debts + interests" descending and take top 10
    df_top10 = df_filtered.sort_values(by='crh04_2', ascending=False).head(10)
    
    # Select the required columns for the output
    result = df_top10[['folio', 'su021', 'vlh07c', 'in01c_2', 'crh04_2']].copy()
    
    # Rename columns to match the question requirements exactly
    result = result.rename(columns={
        'folio': 'Household ID',
        'su021': 'Parcels/Owned Land',
        'vlh07c': 'House security system',
        'in01c_2': 'Last 12 months amount received firing liquidation?',
        'crh04_2': 'Value pesos total debts + interests'
    })
    
    return result