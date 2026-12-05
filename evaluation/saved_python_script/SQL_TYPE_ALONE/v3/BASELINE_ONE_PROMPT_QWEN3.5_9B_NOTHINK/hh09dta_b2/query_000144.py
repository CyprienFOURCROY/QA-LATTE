import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Filter households where "HHM owns motor vehicle?" is Yes (1)
    # Column in ii_ah is 'ah03d'
    mask_vehicle = df_ah['ah03d'] == 1.0
    
    # Filter portad to get states for these households
    df_portad_filtered = df_portad[mask_vehicle]
    
    # Map state codes to names
    df_portad_filtered['state_name'] = df_portad_filtered['ent'].map(state_map)
    
    # Merge with su table to get seed expenses
    # Merge on folio
    df_merged = df_portad_filtered.merge(df_su, on='folio', how='inner')
    
    # Extract seed expense column: 'su234'
    # Treat missing values as 0
    df_merged['seed_expense'] = df_merged['su234'].fillna(0)
    
    # Group by state_name and calculate average seed expense
    avg_expense = df_merged.groupby('state_name')['seed_expense'].mean().reset_index()
    avg_expense.columns = ['State', 'Average_Seed_Expense']
    
    # Sort by average expense descending and take top 10
    top_10 = avg_expense.sort_values('Average_Seed_Expense', ascending=False).head(10)
    
    # Reorder columns to match expected output format if necessary, but standard is State, Value
    # The question asks for "Which 10 values of State... and that average"
    # We will return State and the average value.
    
    return top_10