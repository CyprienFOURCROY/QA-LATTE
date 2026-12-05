import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: The metadata says possible values are 1: Yes, 2: No.
    mask_nna = df_nna['nna01'] == 1.0
    
    # Filter households where State is not missing (ent is not NaN)
    # Although the sample shows 20.0, we should be safe.
    mask_portad = df_portad['ent'].notna()
    
    # Get the list of folios that satisfy the NNA condition
    folios_nna_yes = df_nna[mask_nna]['folio'].tolist()
    
    # Filter the portad table to get states for these households
    df_portad_filtered = df_portad[df_portad['folio'].isin(folios_nna_yes)]
    
    # Filter the in table to get income data for these households
    df_in_filtered = df_in[df_in['folio'].isin(folios_nna_yes)]
    
    # Map folios to states from portad
    folio_to_state = df_portad_filtered.set_index('folio')['ent'].to_dict()
    
    # Map folios to 'Amount received directly Other Government Program' from in table
    # Column name: in02a10
    # Treat missing values as 0
    df_in_filtered['in02a10_clean'] = df_in_filtered['in02a10'].fillna(0)
    
    # Create a mapping of folio to total amount
    folio_to_amount = df_in_filtered.set_index('folio')['in02a10_clean'].to_dict()
    
    # Combine data: folio -> state, amount
    results = []
    for folio in folios_nna_yes:
        state = folio_to_state.get(folio)
        amount = folio_to_amount.get(folio, 0.0)
        
        if state is not None:
            results.append({
                'state': state,
                'total_amount': amount,
                'count': 1
            })
    
    # Create a DataFrame from the results
    df_result = pd.DataFrame(results)
    
    if df_result.empty:
        return pd.DataFrame(columns=['state', 'total_amount', 'count'])
    
    # Group by state, sum total_amount, sum count
    df_grouped = df_result.groupby('state', as_index=False).agg(
        total_amount=('total_amount', 'sum'),
        count=('count', 'sum')
    )
    
    # Filter groups where total_amount >= 10000
    df_filtered = df_grouped[df_grouped['total_amount'] >= 10000]
    
    # Sort by total_amount descending
    df_sorted = df_filtered.sort_values(by='total_amount', ascending=False)
    
    # Select only required columns and rename 'state' to 'ent' if needed? 
    # The question asks for "State", usually implies the value. 
    # Let's keep the column name 'state' or map it to 'ent' based on typical output expectations?
    # The question asks: "For each value of 'State'... what is the total... and the number..."
    # It doesn't specify the output column names, but standard practice is to use the variable name or a descriptive one.
    # I will use 'state', 'total_amount', 'count'.
    
    return df_sorted[['state', 'total_amount', 'count']]