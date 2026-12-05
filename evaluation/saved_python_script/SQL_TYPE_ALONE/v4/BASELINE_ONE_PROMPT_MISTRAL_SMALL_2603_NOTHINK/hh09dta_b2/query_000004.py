import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households where unemployment/failure occurred in last 5 years
    unemployed_households = df_se[df_se['se01c'] == 1.0]['folio'].unique()

    # Get state information for these households
    df_portad_unemployed = df_portad[df_portad['folio'].isin(unemployed_households)]

    # Count households by state
    state_counts = df_portad_unemployed['ent'].value_counts().reset_index()
    state_counts.columns = ['State', 'HouseholdCount']

    # Get state names mapping
    state_names = {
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

    # Add state names
    state_counts['StateName'] = state_counts['State'].map(state_names)

    # Get households with recorded "Value living house" (ah04a_2 not null)
    df_ah_unemployed = df_ah[df_ah['folio'].isin(unemployed_households)]
    households_with_value = df_ah_unemployed[df_ah_unemployed['ah04a_2'].notna()]['folio'].unique()

    # Count households with value by state
    state_with_value_counts = df_portad_unemployed[df_portad_unemployed['folio'].isin(households_with_value)]['ent'].value_counts().reset_index()
    state_with_value_counts.columns = ['State', 'HouseholdWithValueCount']

    # Merge counts
    result = pd.merge(state_counts, state_with_value_counts, on='State', how='left')
    result['HouseholdWithValueCount'] = result['HouseholdWithValueCount'].fillna(0).astype(int)

    # Select top 10 states by household count
    top_10 = result.nlargest(10, 'HouseholdCount')

    # Reorder columns and rename
    final_result = top_10[['StateName', 'HouseholdCount', 'HouseholdWithValueCount']].rename(
        columns={'StateName': 'State', 'HouseholdCount': 'NumberOfHouseholds', 'HouseholdWithValueCount': 'NumberWithValueLivingHouse'}
    )

    return final_result