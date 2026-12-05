import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge portad and ah on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter for households where HHM owns living house (ah03a == 1)
    owns_house = merged[merged['ah03a'] == 1.0]

    # Group by state (ent) and count households with living house
    state_counts = owns_house.groupby('ent').size().reset_index(name='households_with_house')

    # Filter states with at least 5 households
    state_counts = state_counts[state_counts['households_with_house'] >= 5]

    # Sort by count descending and take top 5
    top_states = state_counts.sort_values('households_with_house', ascending=False).head(5)

    # Get state names from the mapping
    state_mapping = {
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

    # Add state names
    top_states['state_name'] = top_states['ent'].map(state_mapping)

    # Calculate total households and average age per state
    state_stats = merged.groupby('ent').agg(
        total_households=('folio', 'nunique'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Merge with top_states
    result = pd.merge(top_states, state_stats, on='ent', how='left')

    # Select and rename columns
    result = result[['state_name', 'households_with_house', 'total_households', 'avg_age']]
    result.columns = ['State', 'Households with living house', 'Total households', 'Average Age Interviewed']

    return result