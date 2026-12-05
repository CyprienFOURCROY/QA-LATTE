import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a == 1)
    # Note: The sample shows inr02a as 3.0 for 'No' and 3.0 for 'Yes' in the sample provided in the prompt description?
    # Wait, let's re-read the sample carefully.
    # Sample for ii_inr: {'folio': '000010AP00', 'inr02a': 3.0, ...}
    # Metadata says: "inr02a" means: Last 12 months HHM produce/sell dairy food. Possible values: 1: Yes, 3: No.
    # The sample data shows 3.0. This implies the sample row might be a 'No' or the data is encoded differently than the metadata suggests for the specific sample row, OR the sample row is just an example and not necessarily a 'Yes'.
    # However, the question asks to filter where it is "Yes". Based on metadata, "Yes" is 1.
    # Let's assume the standard encoding: 1 = Yes, 3 = No.
    
    mask_dairy = df_inr['inr02a'] == 1.0
    df_filtered = df_inr[mask_dairy].copy()
    
    if df_filtered.empty:
        return pd.DataFrame(columns=["state", "avg_age", "max_house_value", "count"])

    # Merge with ii_portad to get 'edad' and 'ent' (State)
    # Merge on 'folio'
    df_merged = df_filtered.merge(df_portad[['folio', 'edad', 'ent']], on='folio', how='left')
    
    # Merge with ii_ah to get 'ah04a_2' (Value living house)
    # Merge on 'folio'
    df_merged = df_merged.merge(df_ah[['folio', 'ah04a_2']], on='folio', how='left')
    
    # Drop rows where 'ah04a_2' is missing (NaN) as per instruction "ignoring missing values" for the max calculation,
    # but we need to be careful. The instruction says "maximum ... of these households (ignoring missing values)".
    # This usually means when calculating the max per group, ignore NaNs.
    # However, if a household has no value for living house, it shouldn't contribute to the max of that group if we are strict,
    # but typically "ignoring missing values" in aggregation means `max(..., skipna=True)`.
    # The constraint "for which the maximum ... is greater than 500000" implies we calculate the max per state from the available values.
    
    # Group by State ('ent')
    # We need to calculate:
    # 1. Average Age Interviewed ('edad') per state.
    # 2. Maximum Value living house ('ah04a_2') per state (ignoring NaNs).
    # 3. Count of households per state.
    
    # Filter out rows where 'ah04a_2' is NaN if we want to ensure the max is derived from valid values?
    # Actually, `max(skipna=True)` handles NaNs automatically.
    # But if ALL values in a state are NaN, max will be NaN.
    
    grouped = df_merged.groupby('ent', as_index=False).agg(
        avg_age=('edad', 'mean'),
        max_house_value=('ah04a_2', 'max'),
        count=('folio', 'count')
    )
    
    # Apply filters:
    # 1. max_house_value > 500000
    # 2. avg_age > 35
    # 3. count >= 10
    
    result = grouped[
        (grouped['max_house_value'] > 500000) & 
        (grouped['avg_age'] > 35) & 
        (grouped['count'] >= 10)
    ].copy()
    
    # Sort by avg_age descending to get the top 5
    result = result.sort_values(by='avg_age', ascending=False).head(5)
    
    # Map 'ent' to State names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila', 6: 'Colima',
        7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato', 12: 'Guerrero',
        13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán', 17: 'Morelos',
        18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro',
        25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz',
        31: 'Yucatán', 32: 'Zacatecas'
    }
    
    result['state'] = result['ent'].map(state_map)
    
    # Select and rename columns as requested: "State", "average Age Interviewed", "maximum Value living house", "number of these households"
    # The question asks for: "Which 5 values of 'State' ... and for each, also give that average, and the maximum ... and number ..."
    # Output columns: state, avg_age, max_house_value, count
    
    final_df = result[['state', 'avg_age', 'max_house_value', 'count']].copy()
    
    # Ensure float types for numeric columns if necessary, though pandas usually handles it.
    # The question asks for the top 5. If fewer than 5 exist, return what exists.
    
    return final_df