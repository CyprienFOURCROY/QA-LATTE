import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM owns motor vehicle?" is "Yes"
    # Column in ii_ah is 'ah03d'
    mask_vehicle = df_ah['ah03d'] == 1.0

    # Filter households where "Amount received directly Other Government Program" > 0
    # Column in ii_in is 'in02a10'
    mask_income = df_in['in02a10'] > 0.0

    # Combine masks
    mask_combined = mask_vehicle & mask_income

    # Get the folios that satisfy both conditions
    valid_folios = df_ah.loc[mask_combined, 'folio'].unique()

    # Filter the portad table to get age and state for these households
    df_filtered = df_portad[df_portad['folio'].isin(valid_folios)]

    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Create a mapping for state codes
    df_filtered['state_name'] = df_filtered['ent'].map(state_map)

    # Calculate average age per state
    avg_age_by_state = df_filtered.groupby('state_name')['edad'].mean().reset_index()
    avg_age_by_state.columns = ['state', 'avg_age']

    # Calculate total income per state
    # We need to sum 'in02a10' for all rows in the filtered set belonging to each folio
    # Since multiple individuals (rows) can belong to one folio, we must aggregate by folio first
    df_income_agg = df_in[df_in['folio'].isin(valid_folios)][['folio', 'in02a10']].copy()
    df_income_agg['total_income'] = df_income_agg['in02a10']
    total_income_by_folio = df_income_agg.groupby('folio')['total_income'].sum().reset_index()
    total_income_by_folio.columns = ['folio', 'total_income']

    # Merge income back to portad filtered data to get state for each folio
    df_income_state = df_filtered[['folio', 'state']].merge(total_income_by_folio, on='folio')
    total_income_by_state = df_income_state.groupby('state')['total_income'].sum().reset_index()
    total_income_by_state.columns = ['state', 'total_income']

    # Merge average age and total income
    result = avg_age_by_state.merge(total_income_by_state, on='state', how='inner')

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Reorder columns
    result = result[['state', 'avg_age', 'total_income']]

    return result