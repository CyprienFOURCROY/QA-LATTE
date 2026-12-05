import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months amount received pension?" is "Value in pesos"
    df_filtered = df_in[df_in['in01e_1'] == 1]

    # Merge the filtered dataframe with the portad dataframe
    df_merged = pd.merge(df_filtered, df_portad, on='folio')

    # Replace missing values in "Last 12 months amount received pension" with 0
    df_merged['in01e_2'] = df_merged['in01e_2'].fillna(0)

    # Group by "State" and calculate the average total "Last 12 months amount received pension"
    df_grouped = df_merged.groupby('ent')['in01e_2'].mean().reset_index()

    # Map state codes to their corresponding names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro',
        25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz', 31: 'Yucatán',
        32: 'Zacatecas'
    }
    df_grouped['ent'] = df_grouped['ent'].map(state_map)

    # Sort the dataframe by the average total "Last 12 months amount received pension" in descending order
    df_sorted = df_grouped.sort_values(by='in01e_2', ascending=False)

    return df_sorted