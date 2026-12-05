import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # 1. Merge the tables
    df_merged = pd.merge(df_portad, df_in, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_ah, on='folio', how='inner')

    # 2. Apply filtering conditions
    # a. "Result Interview" (rel) is 20
    # b. "Last 12 months HHM produce/sell dairy food" (inr02a) is 1 (Yes)
    # c. "HHM owns living house?" (ah03a) is 1 (Yes)
    filtered_df = df_merged[
        (df_merged['rel'] == 20) &
        (df_merged['inr02a'] == 1) &
        (df_merged['ah03a'] == 1)
    ].copy()

    # 3. Define State mapping for clarity (optional, but good practice)
    state_mapping = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México',
        16: 'Michoacán', 17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León',
        20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro', 25: 'Sinaloa',
        26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz',
        31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Map numerical state codes to state names
    filtered_df['State'] = filtered_df['ent'].map(state_mapping)
    
    # Filter out rows where State mapping failed (shouldn't happen if data is clean)
    filtered_df.dropna(subset=['State'], inplace=True)

    # 4. Calculate average age and count per state
    state_stats = filtered_df.groupby('State').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # 5. Filter states with at least 5 households
    filtered_stats = state_stats[state_stats['count'] >= 5]

    # 6. Select the top 5 states with the highest average age
    top_5_states = filtered_stats.sort_values(by='average_age', ascending=False).head(5)

    # 7. Format the output
    result = []
    for index, row in top_5_states.iterrows():
        result.append({
            "State": row['State'],
            "average_age": row['average_age'],
            "count": int(row['count'])
        })

    return pd.DataFrame(result)