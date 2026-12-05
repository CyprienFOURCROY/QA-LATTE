import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where "Amount received directly Other Government Program" (in02a10) > 0
    # Note: The column name in the schema is 'in02a10'.
    mask_in = df_in['in02a10'] > 0

    # Filter households where "Value living house" (ah04a_2) is not null
    mask_ah = df_ah['ah04a_2'].notna()

    # Combine masks to get the subset of households meeting both criteria
    # We need to join on 'folio' first
    df_in_filtered = df_in[mask_in]
    df_ah_filtered = df_ah[mask_ah]

    # Merge the two filtered datasets on 'folio'
    # We use an inner join to ensure we only keep households present in both filtered sets
    merged = df_in_filtered.merge(df_ah_filtered, on='folio', how='inner')

    # Map the 'ent' column to state names
    state_map = {
        2: 'Baja California',
        3: 'Baja California Sur',
        4: 'Campeche',
        5: 'Coahuila',
        6: 'Colima',
        7: 'Chiapas',
        9: 'Distrito Federal',
        10: 'Durango',
        11: 'Guanajuato',
        12: 'Guerrero',
        13: 'Hidalgo',
        14: 'Jalisco',
        15: 'Estado de México',
        16: 'Michoacán',
        17: 'Morelos',
        18: 'Nayarit',
        19: 'Nuevo León',
        20: 'Oaxaca',
        21: 'Puebla',
        22: 'Querétaro',
        25: 'Sinaloa',
        26: 'Sonora',
        28: 'Tamaulipas',
        29: 'Tlaxcala',
        30: 'Veracruz',
        31: 'Yucatán',
        32: 'Zacatecas'
    }

    merged['State'] = merged['ent'].map(state_map)

    # Filter for states with average "Value living house" >= 50000
    # Group by State and calculate mean and count
    grouped = merged.groupby('State').agg(
        avg_house_value=('ah04a_2', 'mean'),
        count_households=('folio', 'count')
    ).reset_index()

    # Filter rows where avg_house_value >= 50000
    filtered_states = grouped[grouped['avg_house_value'] >= 50000]

    # Sort by avg_house_value descending and take top 5
    top_5 = filtered_states.sort_values(by='avg_house_value', ascending=False).head(5)

    # Select and rename columns for the final output
    result = top_5[['State', 'avg_house_value', 'count_households']].copy()
    result.columns = ['State', 'average_value_living_house', 'number_of_households']

    return result