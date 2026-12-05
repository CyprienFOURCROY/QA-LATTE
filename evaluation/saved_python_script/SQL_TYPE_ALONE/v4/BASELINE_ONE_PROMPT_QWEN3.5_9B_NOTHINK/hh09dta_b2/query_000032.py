import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Filter 1: "Total debts + interests" is "Value"
    # In ii_crh, crh04_1 indicates if the value is recorded (1: Value, 8: DK)
    mask_debt_value = df_crh['crh04_1'] == 1.0

    # Filter 2: "Youths locality graffiti neighbors did something?" is "Very probable" or "Probable"
    # In ii_vlh, vlh01p corresponds to this question.
    # Values: 1: Very probable, 2: Probable, 3: Less probable, 4: Least probable, 8: DK
    mask_graffiti = (df_vlh['vlh01p'] == 1.0) | (df_vlh['vlh01p'] == 2.0)

    # Filter 3: "Last 12 months HHM produce/sell egg" is "Yes"
    # In ii_inr, inr02d corresponds to this question.
    # Values: 1: Yes, 3: No
    mask_egg = df_inr['inr02d'] == 1.0

    # Merge all tables on 'folio'
    df_merged = df_portad.merge(df_crh, on='folio', how='inner')
    df_merged = df_merged.merge(df_vlh, on='folio', how='inner')
    df_merged = df_merged.merge(df_inr, on='folio', how='inner')

    # Apply all filters
    df_filtered = df_merged[mask_debt_value & mask_graffiti & mask_egg]

    # Map 'ent' to State names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México',
        16: 'Michoacán', 17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca',
        21: 'Puebla', 22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas',
        29: 'Tlaxcala', 30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    df_filtered['State'] = df_filtered['ent'].map(state_map)

    # Group by State and calculate required metrics
    # 1. Count of households
    # 2. Count of households with recorded "Since what year lives in house" (vlh02_1 == 1.0)
    # 3. Average "Value pesos total debts + interests" (crh04_2), ignoring NaNs
    result = df_filtered.groupby('State').agg(
        count_households=('folio', 'count'),
        count_since_year=('vlh02_1', lambda x: (x == 1.0).sum()),
        avg_debt_value=('crh04_2', 'mean')
    ).reset_index()

    # Sort by count_households descending and take top 10
    result = result.sort_values(by='count_households', ascending=False).head(10)

    # Select and rename columns for final output
    final_df = result[['State', 'count_households', 'count_since_year', 'avg_debt_value']].copy()
    final_df.columns = ['State', 'number_of_households', 'households_with_since_year', 'average_debt_value']

    return final_df