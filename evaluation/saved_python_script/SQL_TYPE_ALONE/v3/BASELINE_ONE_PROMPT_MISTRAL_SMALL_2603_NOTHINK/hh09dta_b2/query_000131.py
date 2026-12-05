import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge tables on 'folio' and 'ls'
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where "Value electronic device?" is "Yes" and value > 0
    filtered = merged[
        (merged['ah03e'] == 1) &
        (merged['ah04e_2'] > 0)
    ]

    # Group by 'ent' (State) and calculate required metrics
    grouped = filtered.groupby('ent').agg(
        count=('ah04e_2', 'size'),
        avg_value=('ah04e_2', 'mean')
    ).reset_index()

    # Filter groups with at least 3 households and average value > 1000
    valid_groups = grouped[
        (grouped['count'] >= 3) &
        (grouped['avg_value'] > 1000)
    ]

    # Sort by average value descending and take top 10
    top_10 = valid_groups.sort_values('avg_value', ascending=False).head(10)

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
    result = top_10[['state_name', 'avg_value', 'count']].rename(
        columns={
            'state_name': 'State',
            'avg_value': 'Average Value',
            'count': 'Number of Households'
        }
    )

    return result