import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_vlh, on='folio', how='inner')
    df = df.merge(df_se, on='folio', how='inner')

    # Filter: "District guards whites/paramilitaries?" (vlh01g) is "Yes" (1)
    # AND "Do not know help HH events" (se05_1k) is 11
    mask = (df['vlh01g'] == 1) & (df['se05_1k'] == 11)
    df_filtered = df[mask]

    if df_filtered.empty:
        return pd.DataFrame({"state": [], "avg_age": []})

    # Calculate average age for each state
    state_avg_age = df_filtered.groupby('ent')['edad'].mean().reset_index()
    state_avg_age.columns = ['state', 'avg_age']

    # Calculate global average age
    global_avg_age = df_filtered['edad'].mean()

    # Filter states where average age > global average age
    df_filtered_states = state_avg_age[state_avg_age['avg_age'] > global_avg_age]

    # Sort by average age descending and take top 5
    result = df_filtered_states.sort_values('avg_age', ascending=False).head(5)

    # Format state codes to names based on the metadata
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    result['state'] = result['state'].map(state_map)

    return result[["state", "avg_age"]]