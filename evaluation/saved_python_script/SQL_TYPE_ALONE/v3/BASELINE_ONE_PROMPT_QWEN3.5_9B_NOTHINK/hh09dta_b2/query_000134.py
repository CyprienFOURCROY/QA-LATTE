import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and crh on folio
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    
    # Filter where crh02_1 is 1 (Value)
    # crh02_1: Last 12 months money owed credit/loans. 1: Value
    filtered = merged[merged['crh02_1'] == 1.0].copy()
    
    # Prepare the debt value column
    # crh02_2: Last 12 months money value in pesos owed credit/loans
    # Treat missing values as 0
    debt_value = filtered['crh02_2'].fillna(0.0)
    
    # Group by state and find the maximum debt value for each state
    max_debt_by_state = filtered.groupby('ent')['debt_value'].max().reset_index()
    max_debt_by_state.columns = ['ent', 'max_debt']
    
    # Sort by max_debt descending and take top 5
    top_5 = max_debt_by_state.sort_values('max_debt', ascending=False).head(5)
    
    # Map state codes to names
    top_5['State'] = top_5['ent'].map(state_map)
    
    # Select columns and sort by State for consistent output (optional, but good practice)
    result = top_5[['State', 'max_debt']].sort_values('State')
    
    return result