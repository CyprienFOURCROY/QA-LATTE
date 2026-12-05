import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Step 1: Identify states where at least one household received Pronjag (Yes)
    # Pronjag corresponds to column 'in03b' in ii_in
    # "Yes" is represented by 1.0
    states_with_pronjag = df_in[df_in['in03b'] == 1.0]['folio'].unique()
    
    # Get the set of states for these households
    # We need to join with portad to get the 'ent' (State) column
    states_with_pronjag_df = df_portad[df_portad['folio'].isin(states_with_pronjag)]['ent'].unique()
    
    # Step 2: Filter households in ii_ah where "HHM owns motor car?" is "Yes"
    # This corresponds to column 'ah03d1'
    # "Yes" is represented by 1.0
    df_ah_motor_car = df_ah[df_ah['ah03d1'] == 1.0]

    # Step 3: Filter these households to only include those whose State is in the list from Step 1
    # We need to join df_ah_motor_car with df_portad on 'folio' to get the 'ent' column
    df_merged = df_ah_motor_car.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    
    # Filter by the states identified in Step 1
    df_filtered = df_merged[df_merged['ent'].isin(states_with_pronjag_df)]

    # Step 4: Calculate the average "Age Interviewed" ('edad') for each State ('ent')
    # We need to join with df_portad again to get 'edad' if it wasn't already joined, 
    # but since we merged with portad, 'edad' is available.
    # However, the merge above was on 'folio' and 'ent'. 'edad' is in portad.
    # Let's ensure we have 'edad' in the merged dataframe.
    # The previous merge: df_ah_motor_car (has folio) + df_portad (has folio, ent, edad)
    # Result df_merged has: folio, ah columns, ent, edad, ls, rel.
    
    # Group by 'ent' and calculate mean of 'edad'
    avg_age_by_state = df_filtered.groupby('ent')['edad'].mean().reset_index()
    avg_age_by_state.columns = ['ent', 'average_age']

    # Step 5: Sort by average_age descending and take the top 3
    top_3_states = avg_age_by_state.sort_values(by='average_age', ascending=False).head(3)

    # Step 6: Format the output
    # The question asks for "Which 3 values of 'State' ... have the highest average 'Age Interviewed' ... For each, also give that average."
    # We need to map the numeric 'ent' code to the state name.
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

    result = top_3_states.copy()
    result['State'] = result['ent'].map(state_map)
    result = result[['State', 'average_age']]

    return result