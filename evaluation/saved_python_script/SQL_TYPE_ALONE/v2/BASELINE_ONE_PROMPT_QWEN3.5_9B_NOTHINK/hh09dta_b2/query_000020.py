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
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    # inr02a: 1 = Yes, 3 = No
    mask_dairy = df_crh['inr02a'] == 1.0
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # crh02_1: 1 = Value, 2 = Did not incur debts, 8 = DK
    mask_credit_value = df_crh['crh02_1'] == 1.0
    
    # Combine masks
    mask_combined = mask_dairy & mask_credit_value
    
    # Subset the dataframe
    df_filtered = df_crh[mask_combined].copy()
    
    if df_filtered.empty:
        return pd.DataFrame({"state_name": [], "avg_debts": []})
    
    # Calculate average "Value pesos total debts + interests" (crh04_2) over all these households
    # ignoring missing values
    avg_debts_overall = df_filtered['crh04_2'].mean()
    
    # Filter for households where average "Value pesos total debts + interests" > overall average
    # We need to group by state first to calculate per-state averages
    df_grouped = df_filtered.groupby('ent').agg({
        'crh04_2': 'mean'
    }).reset_index()
    
    # Rename column for clarity
    df_grouped = df_grouped.rename(columns={'crh04_2': 'avg_debts'})
    
    # Filter groups where avg_debts > avg_debts_overall
    df_above_avg = df_grouped[df_grouped['avg_debts'] > avg_debts_overall]
    
    if df_above_avg.empty:
        return pd.DataFrame({"state_name": [], "avg_debts": []})
    
    # Sort by avg_debts descending and take top 5
    df_top5 = df_above_avg.sort_values('avg_debts', ascending=False).head(5)
    
    # Map state codes to names
    df_top5['state_name'] = df_top5['ent'].map(state_map)
    
    # Select and order columns
    result = df_top5[['state_name', 'avg_debts']].reset_index(drop=True)
    
    return result