import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_crh, on='folio', how='inner')
    df = df.merge(df_ah, on='folio', how='inner')

    # Filter conditions:
    # 1. "HHM owns living house?" (ah03a) is "Yes" (value 1)
    # 2. "Total debts + interests" (crh04_1) is "Value" (value 1)
    # 3. "Value pesos total debts + interests" (crh04_2) > 5000
    mask = (
        (df['ah03a'] == 1.0) &
        (df['crh04_1'] == 1.0) &
        (df['crh04_2'] > 5000)
    )
    df_filtered = df[mask]

    # Map 'ent' to State names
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

    df_filtered['State'] = df_filtered['ent'].map(state_map)

    # Calculate average age per state
    avg_age_by_state = df_filtered.groupby('State')['edad'].mean().reset_index()
    avg_age_by_state.columns = ['State', 'average_age']

    # Sort by average_age descending and take top 5
    result = avg_age_by_state.sort_values('average_age', ascending=False).head(5)

    return result