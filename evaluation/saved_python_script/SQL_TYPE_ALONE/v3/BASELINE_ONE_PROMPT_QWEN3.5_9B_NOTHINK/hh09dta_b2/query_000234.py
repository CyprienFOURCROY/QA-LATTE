import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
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

    # Filter households where "HHM owns living house?" is Yes (1)
    # This corresponds to ah03a == 1.0
    mask_owns_house = df_ah['ah03a'] == 1.0
    df_filtered_ah = df_ah[mask_owns_house]

    # Merge with portad to get state info
    df_merged = df_filtered_ah.merge(df_portad, on=['folio', 'ls'], how='inner')

    # Calculate total value of living house
    # ah04a_1 is indicator (1=Yes, 8=DK), ah04a_2 is value.
    # If indicator is 1, use value. If indicator is 8 (DK) or missing, treat as 0.
    # The prompt says "missing values count as 0". We assume 8 (DK) is also treated as missing/not a valid value for summing.
    df_merged['value_living_house'] = df_merged.apply(
        lambda row: row['ah04a_2'] if row['ah04a_1'] == 1.0 else 0.0, axis=1
    )

    # Map state codes to names
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Group by state and calculate average value
    avg_values = df_merged.groupby('state_name')['value_living_house'].mean().reset_index()
    avg_values.columns = ['State', 'Average_Value_Living_House']

    # Sort by average value descending and take top 5
    top_5 = avg_values.sort_values('Average_Value_Living_House', ascending=False).head(5)

    return top_5