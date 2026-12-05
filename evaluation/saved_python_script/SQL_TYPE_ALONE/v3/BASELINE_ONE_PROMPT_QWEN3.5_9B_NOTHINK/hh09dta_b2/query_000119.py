import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter individuals where TU CASA Y VIVIENDA RURAL (in01a3_1) indicates participation and income received
    # Value 1: Participates in the program and have received income
    mask_individual = df_in['in01a3_1'] == 1.0
    
    # Filter households where at least one individual meets the criteria
    # We need to aggregate by folio to find households with at least one such individual
    df_in_filtered = df_in[mask_individual]
    
    if df_in_filtered.empty:
        return pd.DataFrame({"state": []})
    
    # Get unique households (folios) that have at least one individual meeting the criteria
    households_with_criteria = df_in_filtered['folio'].unique()
    
    # Filter the portad table to only include these households
    df_portad_filtered = df_portad[df_portad['folio'].isin(households_with_criteria)]
    
    # For each state, count the number of interviewed persons (rows in portad) 
    # whose in01a3_1 is 1.0
    # We need to join back to the individual data to check the condition for each person in the household
    # Since the condition is per individual, we filter the portad rows based on whether their folio is in the list
    # and then count them per state.
    
    # Actually, the question asks: "total, across these households, of the household's number of interviewed persons 
    # whose 'Last 12 months amount received TU CASA Y VIVIENDA RURAL' is 'Participates in the program and have received income'"
    
    # This means for each household in the filtered set, we count how many individuals in that household satisfy the condition.
    # Then sum these counts per state.
    
    # Step 1: Identify for each row in df_in if it satisfies the condition (already done: mask_individual)
    # Step 2: Group by folio and sum the boolean mask to get the count per household
    household_counts = df_in_filtered.groupby('folio').size().reset_index(name='count_per_household')
    
    # Step 3: Merge with portad to get the state
    result = household_counts.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    
    # Map ent to state name
    state_map = {
        2: 'Baja California',
        3: 'Baja California Sur',
        4: 'Campeche',
        5: 'Coahuila',
        6: 'Colima',
        7: 'Chiapas',
        9: 'Distrito Federal',
        10: 'Durango',
        11: 'Guanajuato',
        12: 'Guerrero',
        13: 'Hidalgo',
        14: 'Jalisco',
        15: 'Estado de México',
        16: 'Michoacán',
        17: 'Morelos',
        18: 'Nayarit',
        19: 'Nuevo León',
        20: 'Oaxaca',
        21: 'Puebla',
        22: 'Querétaro',
        25: 'Sinaloa',
        26: 'Sonora',
        28: 'Tamaulipas',
        29: 'Tlaxcala',
        30: 'Veracruz',
        31: 'Yucatán',
        32: 'Zacatecas'
    }
    
    result['state'] = result['ent'].map(state_map)
    
    # Group by state and sum the counts
    final_result = result.groupby('state', as_index=False)['count_per_household'].sum()
    
    return final_result