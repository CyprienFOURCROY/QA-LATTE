import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge tables on folio
    df = df_portad.merge(df_ah, on='folio', how='inner')
    df = df.merge(df_vlh, on='folio', how='inner')
    
    # Filter conditions
    # 1. Age >= 18
    # 2. ah03e (Value electronic device?) == 1 (Yes)
    # 3. ah04e_2 (Value electronic device) > 0
    # 4. vlh18a (Total times entered rob house/business/parcel since 2005) == 0
    mask = (
        (df['edad'] >= 18) &
        (df['ah03e'] == 1.0) &
        (df['ah04e_2'] > 0) &
        (df['vlh18a'] == 0.0)
    )
    
    df_filtered = df[mask].copy()
    
    if df_filtered.empty:
        return pd.DataFrame({"state": [], "avg_value": [], "count": []})
    
    # Calculate average value electronic device per state
    df_state_avg = df_filtered.groupby('ent')['ah04e_2'].mean().reset_index()
    df_state_avg.columns = ['ent', 'avg_value']
    
    # Calculate global average
    global_avg = df_filtered['ah04e_2'].mean()
    
    # Filter states with avg > global_avg
    df_state_high = df_state_avg[df_state_avg['avg_value'] > global_avg]
    
    # Sort by avg_value descending and take top 10
    df_state_high = df_state_high.sort_values('avg_value', ascending=False).head(10)
    
    # Add state names and counts
    df_state_high['state'] = df_state_high['ent'].map(state_map)
    df_state_high['count'] = df_filtered.groupby('ent').size().reindex(df_state_high['ent']).values
    
    # Select and order columns
    result = df_state_high[['state', 'avg_value', 'count']].copy()
    
    return result