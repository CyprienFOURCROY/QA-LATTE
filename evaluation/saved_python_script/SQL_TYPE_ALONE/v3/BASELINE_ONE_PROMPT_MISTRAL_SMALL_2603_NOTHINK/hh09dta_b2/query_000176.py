import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Total debts + interests" is "Value" (crh04_1 == 1)
    filtered_crh = df_crh[df_crh['crh04_1'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(filtered_crh, df_portad, on='folio', how='inner')

    # Calculate average "Value pesos total debts + interests" (crh04_2) by state
    state_stats = merged.groupby('ent').agg(
        avg_debt=('crh04_2', 'mean'),
        count=('crh04_2', 'count')
    ).reset_index()

    # Filter states with at least 5 households and average debt > 0
    valid_states = state_stats[(state_stats['count'] >= 5) & (state_stats['avg_debt'] > 0)]

    # Sort by average debt descending and take top 10
    top_states = valid_states.sort_values('avg_debt', ascending=False).head(10)

    # Map state codes to names
    state_mapping = {
        2.0: 'Baja California',
        3.0: 'Baja California Sur',
        4.0: 'Campeche',
        5.0: 'Coahuila',
        6.0: 'Colima',
        7.0: 'Chiapas',
        9.0: 'Distrito Federal',
        10.0: 'Durango',
        11.0: 'Guanajuato',
        12.0: 'Guerrero',
        13.0: 'Hidalgo',
        14.0: 'Jalisco',
        15.0: 'Estado de México',
        16.0: 'Michoacán',
        17.0: 'Morelos',
        18.0: 'Nayarit',
        19.0: 'Nuevo León',
        20.0: 'Oaxaca',
        21.0: 'Puebla',
        22.0: 'Querétaro',
        25.0: 'Sinaloa',
        26.0: 'Sonora',
        28.0: 'Tamaulipas',
        29.0: 'Tlaxcala',
        30.0: 'Veracruz',
        31.0: 'Yucatán',
        32.0: 'Zacatecas'
    }

    top_states['state_name'] = top_states['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_states[['state_name', 'avg_debt', 'count']].rename(
        columns={'state_name': 'State', 'avg_debt': 'Average Debt', 'count': 'Number of Households'}
    )

    return result