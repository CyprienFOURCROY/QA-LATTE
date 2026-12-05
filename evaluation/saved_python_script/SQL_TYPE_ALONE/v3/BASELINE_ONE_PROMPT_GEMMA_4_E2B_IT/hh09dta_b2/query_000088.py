import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh_enriched = tables["ii_crh_enriched"]

    # 1. Filter ii_portad: Age Interviewed >= 25
    df_portad_filtered = df_portad[df_portad['edad'] >= 25].copy()

    # 2. Filter ii_ah: HHM owns motor vehicle? is "Yes" (ah03d = 1)
    df_ah_filtered = df_ah[df_ah['ah03d'] == 1].copy()

    # 3. Filter ii_crh_enriched: Last 12 months money owed credit/loans is "Value" (crh02_1 = 1)
    df_crh_filtered = df_crh_enriched[df_crh_enriched['crh02_1'] == 1].copy()

    # 4. Join the filtered datasets
    merged_df = pd.merge(df_portad_filtered, df_ah_filtered, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_crh_filtered, on='folio', how='inner')

    # 5. Map 'ent' (State code) to State name using metadata
    state_mapping = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México',
        16: 'Michoacán', 17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León',
        20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro', 25: 'Sinaloa',
        26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz',
        31: 'Yucatán', 32: 'Zacatecas'
    }
    merged_df['State'] = merged_df['ent'].map(state_mapping)

    # 6. Aggregate: Calculate average 'crh02_2' (money owed in pesos) by State
    # Ignore missing values (NaN)
    aggregation = merged_df.groupby('State')['crh02_2'].agg(
        average_value='mean',
        count='count'
    ).reset_index()

    # 7. Sort and select the top 5
    result = aggregation.sort_values(by='average_value', ascending=False).head(5)

    # Format the output as required (DataFrame)
    return result