import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house (ah03a == 1)
    owns_living_house = df_ah[df_ah['ah03a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(owns_living_house, df_portad, on=['folio', 'ls'], how='inner')

    # Filter rows where value living house is available and > 150000
    value_living_house = merged[merged['ah04a_2'].notna() & (merged['ah04a_2'] > 150000)]

    # Group by state and calculate average value living house
    state_avg_value = value_living_house.groupby('ent')['ah04a_2'].mean().reset_index()
    state_avg_value.columns = ['ent', 'avg_value_living_house']

    # Filter states with average value > 150000
    high_value_states = state_avg_value[state_avg_value['avg_value_living_house'] > 150000]['ent'].unique()

    # Filter households in these states
    filtered_households = value_living_house[value_living_house['ent'].isin(high_value_states)]

    # Merge with ii_in to get amount received directly Other Government Program
    merged_in = pd.merge(filtered_households, df_in, on=['folio', 'ls'], how='inner')

    # Calculate average amount received directly Other Government Program (in02a10) ignoring missing values
    state_avg_program = merged_in[merged_in['in02a10'].notna()].groupby('ent').agg(
        avg_program=('in02a10', 'mean'),
        avg_value_living_house=('ah04a_2', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Sort by avg_program descending and take top 5
    top_5_states = state_avg_program.nlargest(5, 'avg_program')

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

    top_5_states['state_name'] = top_5_states['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_5_states[['state_name', 'avg_program', 'avg_value_living_house', 'count']].rename(
        columns={
            'state_name': 'State',
            'avg_program': 'Average Amount Received Directly Other Government Program',
            'avg_value_living_house': 'Average Value Living House',
            'count': 'Number of Households'
        }
    )

    return result