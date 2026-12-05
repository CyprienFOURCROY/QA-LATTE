import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns motor vehicle?" is "Yes" (1)
    # In ii_ah, column is 'ah03d'. Values are 1 (Yes) or 3 (No).
    mask_vehicle = df_ah['ah03d'] == 1.0

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (1)
    # In ii_nna, column is 'nna01'. Values are 1 (Yes) or 2 (No).
    mask_business = df_nna['nna01'] == 1.0

    # Join the tables on 'folio' and 'ls' to get the combined dataset
    # First join portad and ah
    df_ah_portad = df_portad.merge(df_ah[['folio', 'ls', 'ah03d']], on=['folio', 'ls'], how='inner')
    
    # Then join with nna
    df_combined = df_ah_portad.merge(df_nna[['folio', 'ls', 'nna01', 'nna02']], on=['folio', 'ls'], how='inner')

    # Apply both filters
    df_filtered = df_combined[(mask_vehicle) & (mask_business)]

    # Map 'ent' to 'State' (though the question asks for average per State, 
    # and 'ent' is the column representing State. We will group by 'ent').
    # The question asks for the average of "Last 12 months number non-ag business owned/shared"
    # which corresponds to column 'nna02'.
    
    # Group by 'ent' (State)
    result = df_filtered.groupby('ent')['nna02'].agg(['mean', 'count']).reset_index()
    
    # Rename columns to match expected output format if necessary, 
    # but standard aggregation names are usually acceptable. 
    # Let's rename for clarity: 'mean' -> 'average_nna_business', 'count' -> 'household_count'
    result.columns = ['State', 'average_nna_business', 'household_count']

    return result