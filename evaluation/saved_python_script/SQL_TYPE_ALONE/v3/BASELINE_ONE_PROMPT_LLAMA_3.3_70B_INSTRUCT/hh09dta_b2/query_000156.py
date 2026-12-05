import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Merge the dataframes
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    # Filter the data
    filtered_df = merged_df[(merged_df['vlh04'] >= 3) & (merged_df['in03a'] == 1)]

    # Group by 'ent' and count the number of households
    grouped_df = filtered_df.groupby('ent').agg({'folio': 'count', 'ent': 'first'}).reset_index()
    grouped_df = grouped_df.rename(columns={'folio': 'number_of_households', 'ent': 'state'})

    # Filter the states with at least 100 households
    filtered_grouped_df = grouped_df[grouped_df['number_of_households'] >= 100]

    # Sort the data by 'number_of_households' in descending order and select the top 5
    top_5_df = filtered_grouped_df.sort_values(by='number_of_households', ascending=False).head(5)

    # Map the state codes to their corresponding names
    state_codes = {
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
    top_5_df['state'] = top_5_df['state'].map(state_codes)

    # Add a column for the total number of households
    total_households = df_portad.groupby('ent').size().reset_index(name='total_households')
    top_5_df = pd.merge(top_5_df, total_households, on='state')

    return top_5_df[['state', 'total_households', 'number_of_households']]