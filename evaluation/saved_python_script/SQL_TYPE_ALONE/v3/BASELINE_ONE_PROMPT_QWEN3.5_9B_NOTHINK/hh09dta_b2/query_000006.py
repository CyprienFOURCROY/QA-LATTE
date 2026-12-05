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
    filtered = merged[merged['crh02_1'] == 1.0]
    
    # Group by state (ent) and calculate mean of crh02_2 (value in pesos)
    # Ignore missing values (NaN) automatically handled by mean()
    group_stats = filtered.groupby('ent')['crh02_2'].agg(['mean', 'count']).reset_index()
    
    # Filter groups where mean > 10000
    high_debt = group_stats[group_stats['mean'] > 10000]
    
    # Sort by mean descending and take top 10
    top_10 = high_debt.sort_values('mean', ascending=False).head(10)
    
    # Create result dataframe with required columns
    result = top_10[['ent', 'mean', 'count']].copy()
    result.columns = ['State', 'average_credit_loans', 'num_households']
    
    # Map state codes to names
    result['State'] = result['State'].map(state_map)
    
    return result