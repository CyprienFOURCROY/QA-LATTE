import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households based on conditions
    # 1. "HHM owns domestic appliance?" (ah03g) is "Yes" (1)
    # 2. "Value domestic appliance?" (ah04g_1) is "Yes" (1)
    # 3. "Value domestic appliance" (ah04g_2) > 0
    # 4. "HHM owns/shares non-ag business" (nna01) is "Yes" (1)

    # Start with the household-level table ii_ah
    # We need to join with ii_portad to get 'ent' (State) and ii_nna to get 'nna01'
    
    # First, filter ii_ah for the appliance conditions
    # ah03g == 1, ah04g_1 == 1, ah04g_2 > 0
    mask_ah = (
        (df_ah['ah03g'] == 1.0) & 
        (df_ah['ah04g_1'] == 1.0) & 
        (df_ah['ah04g_2'] > 0)
    )
    df_ah_filtered = df_ah[mask_ah]

    # Join with ii_nna to filter by nna01 == 1
    # Join on 'folio'
    df_ah_nna = df_ah_filtered.merge(df_nna, on='folio', how='inner')
    mask_nna = (df_ah_nna['nna01'] == 1.0)
    df_ah_nna_filtered = df_ah_nna[mask_nna]

    # Join with ii_portad to get 'ent' (State)
    # Join on 'folio'
    df_final = df_ah_nna_filtered.merge(df_portad, on='folio', how='inner')

    # Group by 'ent' (State) and calculate the average of 'ah04g_2' (Value domestic appliance)
    avg_by_state = df_final.groupby('ent')['ah04g_2'].mean().reset_index()
    avg_by_state.columns = ['State', 'Avg_Value']

    # Calculate the overall average of the averages
    overall_avg = avg_by_state['Avg_Value'].mean()

    # Filter states where the average is greater than the overall average
    result = avg_by_state[avg_by_state['Avg_Value'] > overall_avg].copy()

    # Sort from highest to lowest average
    result = result.sort_values(by='Avg_Value', ascending=False)

    # Rename columns to match expected output format if necessary, 
    # but the question asks for "State" and the average value.
    # The example output format suggests a specific column name might be needed, 
    # but usually, returning the grouped data is sufficient. 
    # Let's ensure the column names are clear.
    result.columns = ['State', 'average_value_domestic_appliance']

    return result