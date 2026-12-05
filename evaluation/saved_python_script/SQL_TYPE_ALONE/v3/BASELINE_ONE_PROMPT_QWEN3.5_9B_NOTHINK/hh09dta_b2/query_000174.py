import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_in = tables["ii_in"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    # inr02a corresponds to this metric
    mask_dairy = df_inr['inr02a'] == 1.0
    
    # Merge portad (for state) and inr (for income) on folio
    # We only need rows where mask_dairy is True
    df_filtered = df_portad[mask_dairy].merge(
        df_in[['folio', 'in02a10']],  # in02a10 is "Amount received directly Other Government Program"
        on='folio', how='inner'
    )
    
    # Map state code to name
    df_filtered['state_name'] = df_filtered['ent'].map(state_map)
    
    # Calculate total "Amount received directly Other Government Program"
    # The column is 'in02a10'. Missing values count as 0.
    # Since the data type is float32, NaNs are already present. We treat them as 0.
    df_filtered['total_other_gov'] = df_filtered['in02a10'].fillna(0)
    
    # Group by state_name and calculate average
    avg_by_state = df_filtered.groupby('state_name')['total_other_gov'].mean().reset_index()
    avg_by_state.columns = ['state', 'average_income']
    
    # Sort by average_income descending and take top 2
    top_2 = avg_by_state.sort_values('average_income', ascending=False).head(2)
    
    return top_2