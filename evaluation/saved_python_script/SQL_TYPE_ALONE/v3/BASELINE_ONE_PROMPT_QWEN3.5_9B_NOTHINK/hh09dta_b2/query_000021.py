import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ls' (Individual ID) to 'folio' (Household ID)
    # Assuming one individual per household in the sample context or that we need to aggregate by folio
    # The question asks about "households", so we need to group by folio.
    # We need to link the security feeling (vlh) with the state (portad).
    # The link is via 'folio'.
    
    # Filter households where "Feel safe at home?" (vlh04) is "Unsafe" (value 3)
    # Note: Metadata says vlh04 values are 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe.
    # The question asks for "Unsafe". This corresponds to value 3.
    # However, sometimes "Unsafe" might be interpreted as 3 or 4. Given the specific phrasing "Unsafe", 
    # and the options are distinct, we look for exactly 3. If the question meant "not safe", it would say so.
    # Let's assume strict match for "Unsafe" -> 3.
    
    unsafe_hh_mask = df_vlh['vlh04'] == 3.0
    
    # Get the folios of these unsafe households
    unsafe_folios = df_vlh[unsafe_hh_mask]['folio'].unique()
    
    # Filter the portad table to only include these households
    # We need to count households per state.
    # Since 'folio' is the household ID, we can group by 'ent' (State) on the filtered portad data.
    # We must ensure we don't double count if a household has multiple individuals in portad.
    # The safest way is to get unique folios per state from the filtered portad.
    
    df_portad_filtered = df_portad[df_portad['folio'].isin(unsafe_folios)]
    
    # Group by State ('ent') and count unique households ('folio')
    counts = df_portad_filtered.groupby('ent')['folio'].nunique()
    
    # Filter states with more than 5 such households
    counts = counts[counts > 5]
    
    # Sort from highest to lowest number of households
    counts = counts.sort_values(ascending=False)
    
    # Create a DataFrame with the result
    # The question asks for "number of these households" for each "State".
    # We need to map the numeric 'ent' codes to state names? 
    # The question asks: "For each value of 'State' occurring...". 
    # Usually, this implies the label (name) of the state, not the code.
    # The metadata provides the mapping.
    
    state_map = {
        2: "Baja California",
        3: "Baja California Sur",
        4: "Campeche",
        5: "Coahuila",
        6: "Colima",
        7: "Chiapas",
        9: "Distrito Federal",
        10: "Durango",
        11: "Guanajuato",
        12: "Guerrero",
        13: "Hidalgo",
        14: "Jalisco",
        15: "Estado de México",
        16: "Michoacán",
        17: "Morelos",
        18: "Nayarit",
        19: "Nuevo León",
        20: "Oaxaca",
        21: "Puebla",
        22: "Querétaro",
        25: "Sinaloa",
        26: "Sonora",
        28: "Tamaulipas",
        29: "Tlaxcala",
        30: "Veracruz",
        31: "Yucatán",
        32: "Zacatecas"
    }
    
    result_df = counts.map(state_map).to_frame(name='count')
    result_df = result_df.reset_index()
    result_df.columns = ['State', 'count']
    
    return result_df