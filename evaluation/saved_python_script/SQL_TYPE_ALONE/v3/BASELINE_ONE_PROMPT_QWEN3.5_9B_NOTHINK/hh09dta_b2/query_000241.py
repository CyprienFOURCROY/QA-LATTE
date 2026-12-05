import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM owns living house?" is Yes (1)
    # We join on 'folio'
    df_filtered = df_ah[df_ah['ah03a'] == 1.0].copy()

    # Map State codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Merge with portad to get 'ent' (State)
    df_merged = df_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='left')

    # Filter for states that exist in the map
    df_merged = df_merged[df_merged['ent'].isin(state_map.keys())]
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Merge with 'in' table to get 'in02a10' (Amount received directly Other Government Program)
    # We need to join on 'folio'
    df_final = df_merged.merge(df_in[['folio', 'in02a10']], on='folio', how='left')

    # Define the columns we need to aggregate
    # 1. Filter for Value living house > 150000
    # ah04a_2 is "Value living house"
    mask_house_value = df_final['ah04a_2'] > 150000

    # Calculate averages only for rows where house value > 150000
    # We need to group by state_name and calculate:
    # - avg_in02a10 (Amount received directly Other Government Program)
    # - avg_ah04a2 (Value living house)
    # - count (number of households)

    # Note: The question asks for the average of "Amount received directly Other Government Program" 
    # of "these households" (the ones with house value > 150000).
    # So we filter the dataframe first, then group.

    df_filtered_house = df_final[mask_house_value].copy()

    if df_filtered_house.empty:
        return pd.DataFrame(columns=["state_name", "avg_other_govt_program", "avg_house_value", "count"])

    # Group by state_name
    grouped = df_filtered_house.groupby('state_name').agg(
        avg_other_govt_program=('in02a10', 'mean'),
        avg_house_value=('ah04a_2', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Sort by avg_other_govt_program descending and take top 5
    result = grouped.sort_values('avg_other_govt_program', ascending=False).head(5)

    # Reorder columns to match the request order: state, avg_program, avg_house, count
    result = result[['state_name', 'avg_other_govt_program', 'avg_house_value', 'count']]

    return result