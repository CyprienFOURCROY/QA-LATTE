import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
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
    
    # Merge tables on folio
    df = df_portad.merge(df_se, on='folio', how='inner')
    df = df.merge(df_crh, on='folio', how='inner')
    
    # Filter: Feel safe at home is "Very safe" (1) or "Safe" (2)
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    safe_mask = (df['vlh04'] == 1) | (df['vlh04'] == 2)
    
    # Filter: Last 12 months money owed credit/loans is "Value" (1)
    # crh02_1: 1=Value, 2=Did not incur debts, 8=DK
    debt_mask = df['crh02_1'] == 1
    
    # Apply filters
    df_filtered = df[safe_mask & debt_mask].copy()
    
    # Select columns needed
    df_filtered = df_filtered[['ent', 'crh04_2']]
    
    # Drop rows where debt value is missing
    df_filtered = df_filtered.dropna(subset=['crh04_2'])
    
    # Group by state and calculate average debt
    avg_debt = df_filtered.groupby('ent')['crh04_2'].mean().reset_index()
    avg_debt.columns = ['state_code', 'avg_debt']
    
    # Sort by average debt descending and take top 5
    top_5 = avg_debt.sort_values('avg_debt', ascending=False).head(5)
    
    # Map state codes to names
    top_5['state_name'] = top_5['state_code'].map(state_map)
    
    # Select final columns
    result = top_5[['state_name', 'avg_debt']]
    
    return result