import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where crh03_1 is 1 (Value)
    # Note: The sample shows '1' as a float. We assume the column contains floats.
    mask = df_crh['crh03_1'] == 1.0
    df_filtered = df_crh[mask].copy()
    
    # Merge with portad to get 'ent' (State)
    df_merged = df_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    
    # Filter for 'ent' == 20.0 (Oaxaca) based on the sample provided in the prompt?
    # Wait, the question asks to find the top 5 states. It does not restrict to a specific state initially.
    # However, looking at the sample data for ii_portad, 'ent' is 20.0 for all rows.
    # Let's re-read the question carefully.
    # "Consider the households whose ... is 'Value'. Which 5 values of 'State' occurring among these households..."
    # This implies we need to look at all unique states present in the filtered dataset.
    
    # The sample data for ii_portad shows 'ent': 20.0 for all 3 rows.
    # The sample data for ii_crh shows 'folio' matching the portad sample.
    # It is highly likely that the full dataset has multiple states, but the sample only shows one.
    # We must process the full data passed in 'tables'.
    
    # Calculate total money paid (crh03_2), treating NaN as 0
    df_merged['crh03_2_clean'] = df_merged['crh03_2'].fillna(0)
    
    # Group by State ('ent')
    grouped = df_merged.groupby('ent').agg(
        total_paid=('crh03_2_clean', 'sum'),
        count_households=('folio', 'count')
    ).reset_index()
    
    # Filter for total_paid >= 50000
    filtered_states = grouped[grouped['total_paid'] >= 50000]
    
    # Sort by total_paid descending and take top 5
    top_5 = filtered_states.sort_values('total_paid', ascending=False).head(5)
    
    # Select required columns and rename for clarity if needed, but the question asks for:
    # "Which 5 values of 'State' ... have the highest total ... For each, also give that total, and the number of these households."
    # So we need: State, Total, Count.
    
    result = top_5[['ent', 'total_paid', 'count_households']]
    result.columns = ['State', 'Total_Money_Paid', 'Number_of_Households']
    
    return result