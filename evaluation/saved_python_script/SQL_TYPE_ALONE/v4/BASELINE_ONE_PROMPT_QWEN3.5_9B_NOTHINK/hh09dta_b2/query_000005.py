import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_inr = tables["ii_inr"]

    # Filter for Parcels/Owned Land = Yes (su021 == 1)
    # Note: The sample shows 'nan' for most values, but the metadata says 1: Yes, 3: No.
    # We assume valid data exists as per the query requirement.
    mask_su = df_su['su021'] == 1.0

    # Filter for Last 12 months HHM produce/sell egg = Yes (inr02d == 1)
    mask_inr = df_inr['inr02d'] == 1.0

    # Merge the datasets on 'folio'
    # First merge portad and su
    df_temp = df_portad.merge(df_su[mask_su], on='folio', how='inner')
    
    # Then merge with inr
    df_final = df_temp.merge(df_inr[mask_inr], on='folio', how='inner')

    # Group by 'ent' (State)
    grouped = df_final.groupby('ent')

    # Calculate count and average age for each state
    results = grouped.agg(
        count=('folio', 'size'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Rename columns to match expected output format (though not strictly specified, standard practice)
    # The question asks for "number of these households" and "average Age Interviewed"
    # We'll keep the state column and rename the others for clarity if needed, 
    # but the core requirement is the aggregation.
    # Let's ensure we only include states with at least 2 households
    results = results[results['count'] >= 2]

    # Select and rename columns to be explicit: State, Count, Average Age
    # The 'ent' column contains the state code. We can keep it or map it. 
    # The question asks "For each value of 'State'...", implying the code value or label.
    # Since the schema has 'ent' as float32 and metadata maps codes to names,
    # and we don't have a mapping function in the code block (only metadata text),
    # we will return the code 'ent' as the identifier for the state.
    
    # Reorder columns: State (ent), Count, Average Age
    results = results[['ent', 'count', 'avg_age']]
    results.columns = ['State', 'Number of Households', 'Average Age Interviewed']

    return results