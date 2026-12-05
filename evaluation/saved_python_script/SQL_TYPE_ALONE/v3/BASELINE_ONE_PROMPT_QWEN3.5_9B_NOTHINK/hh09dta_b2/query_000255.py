import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households where debt status is "Value" (1)
    # crh02_1 == 1.0 indicates "Value"
    mask_debt_value = df_crh['crh02_1'] == 1.0
    
    # Filter households where safety is NOT "Very safe" (1)
    # "Very safe" is 1.0. We want != 1.0.
    # Note: NaN values are not equal to 1.0, so they are included in the "not Very safe" set.
    mask_not_very_safe = df_vlh['vlh04'] != 1.0
    
    # Combine masks
    mask_combined = mask_debt_value & mask_not_very_safe
    
    # Apply mask to both dataframes
    df_portad_filtered = df_portad[mask_combined]
    df_crh_filtered = df_crh[mask_combined]
    df_vlh_filtered = df_vlh[mask_combined]
    
    # Merge on folio
    df_merged = df_portad_filtered.merge(df_crh_filtered, on='folio', how='inner')
    df_merged = df_merged.merge(df_vlh_filtered, on='folio', how='inner')
    
    # Map 'ent' to State names
    ent_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    df_merged['State'] = df_merged['ent'].map(ent_map)
    
    # Map 'vlh04' to safety labels
    safety_map = {
        1.0: 'Very safe',
        2.0: 'Safe',
        3.0: 'Unsafe',
        4.0: 'Very unsafe'
    }
    df_merged['Feel safe at home?'] = df_merged['vlh04'].map(safety_map)
    
    # Prepare the column for aggregation: "Last 12 months money value in pesos owed credit/loans"
    # This corresponds to crh02_2. Missing values count as 0.
    df_merged['debt_value'] = df_merged['crh02_2'].fillna(0)
    
    # Group by State and Feel safe at home?
    grouped = df_merged.groupby(['State', 'Feel safe at home?']).agg(
        avg_debt=('debt_value', 'mean'),
        avg_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()
    
    # Sort by avg_debt descending and take top 10
    result = grouped.nlargest(10, 'avg_debt')
    
    # Reorder columns to match request: State, Feel safe at home?, avg_debt, avg_age, count
    result = result[['State', 'Feel safe at home?', 'avg_debt', 'avg_age', 'count']]
    
    return result