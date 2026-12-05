import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where "Value electronic device?" is "Yes" (ah04e_1 == 1)
    electronic_device_yes = df_ah[df_ah['ah04e_1'] == 1.0]

    # Merge with portad to get state and age information
    merged = pd.merge(electronic_device_yes, df_portad, on=['folio', 'ls'], how='inner')

    # Group by state (ent) and calculate average age and count
    grouped = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Filter states with at least 50 households
    filtered = grouped[grouped['count'] >= 50]

    # Sort by average age descending and take top 10
    top_10 = filtered.sort_values('avg_age', ascending=False).head(10)

    # Map state codes to names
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

    top_10['state_name'] = top_10['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_10[['state_name', 'avg_age', 'count']].rename(
        columns={'state_name': 'state', 'avg_age': 'average_age', 'count': 'num_households'}
    )

    return result