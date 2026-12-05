import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Merge portad and inr on folio
    df_merged = df_portad.merge(df_inr, on='folio', how='inner')

    # Calculate total crafts sold last month per household
    # Column: inr04f
    df_merged['total_crafts'] = df_merged['inr04f'].fillna(0).astype(float)

    # Filter households with total_crafts > 0 for average calculation
    df_positive = df_merged[df_merged['total_crafts'] > 0]
    
    if len(df_positive) == 0:
        return pd.DataFrame({"State": [], "highest_total_crafts": []})

    # Calculate average of total_crafts for households with total > 0
    avg_positive = df_positive['total_crafts'].mean()

    # Filter households where total_crafts > avg_positive
    df_above_avg = df_merged[df_merged['total_crafts'] > avg_positive]

    if len(df_above_avg) == 0:
        return pd.DataFrame({"State": [], "highest_total_crafts": []})

    # Group by State and find the max total_crafts per state
    # Map ent to state name
    df_above_avg['State'] = df_above_avg['ent'].map(state_map)

    max_per_state = df_above_avg.groupby('State')['total_crafts'].max().reset_index()
    max_per_state.columns = ['State', 'highest_total_crafts']

    # Sort descending by highest_total_crafts
    result = max_per_state.sort_values(by='highest_total_crafts', ascending=False)

    return result