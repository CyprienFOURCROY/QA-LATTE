import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]

    # Merge with ii_portad to get "State"
    df_merged = pd.merge(df_crh_filtered, df_portad, on='folio')

    # Compute average "Value pesos total debts + interests" (ignoring missing values)
    avg_debts = df_crh_filtered['crh04_2'].dropna().mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    df_debts_filtered = df_crh_filtered[df_crh_filtered['crh04_2'] > avg_debts]

    # Get the 10 households with the highest "Value pesos total debts + interests"
    df_top_debts = df_debts_filtered.nlargest(10, 'crh04_2')

    # Merge with ii_portad to get "State"
    df_top_debts = pd.merge(df_top_debts, df_portad, on='folio')

    # Map state codes to names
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

    # Create a new column for state names
    df_top_debts['State'] = df_top_debts['ent'].map(state_map)

    # Select the required columns
    result = df_top_debts[['folio', 'State', 'crh04_2']]

    return result