import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Map state code to name
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Filter households where "Last 12 months HHM produce/sell egg" is Yes (1)
    # and "HHM owns poultry?" is Yes (1)
    # We need to join on 'folio'
    
    # Step 1: Filter ii_inr for egg production/selling = 1
    inr_egg_yes = df_inr[df_inr['inr02d'] == 1.0]
    
    # Step 2: Filter ii_ah for poultry ownership = 1
    ah_poultry_yes = df_ah[df_ah['ah03m'] == 1.0]
    
    # Step 3: Find common folios between these two conditions
    common_folios = set(inr_egg_yes['folio']) & set(ah_poultry_yes['folio'])
    
    # Step 4: Filter ii_portad for these folios to get state info
    # Note: The sample shows 'ent' is float32, so we compare with float
    portad_filtered = df_portad[df_portad['folio'].isin(common_folios)]
    
    # Step 5: Get the 'inr04d' (Last month quantity sold: eggs) for these folios
    # Join inr data for the filtered folios
    inr_filtered = df_inr[df_inr['folio'].isin(common_folios)]
    
    # Merge portad (for state) and inr (for egg sales) on folio
    merged = portad_filtered.merge(inr_filtered[['folio', 'inr04d']], on='folio', how='inner')
    
    # Replace NaN with 0 as per instructions
    merged['inr04d'] = merged['inr04d'].fillna(0)
    
    # Group by state ('ent') and sum the egg sales
    state_sales = merged.groupby('ent')['inr04d'].sum().reset_index()
    state_sales.columns = ['state_code', 'total_egg_sales']
    
    # Sort by total sales descending and take top 5
    top_5 = state_sales.sort_values('total_egg_sales', ascending=False).head(5)
    
    # Map state codes to names
    top_5['state_name'] = top_5['state_code'].map(state_map)
    
    # Select only the state names
    result = top_5[['state_name']]
    
    return result