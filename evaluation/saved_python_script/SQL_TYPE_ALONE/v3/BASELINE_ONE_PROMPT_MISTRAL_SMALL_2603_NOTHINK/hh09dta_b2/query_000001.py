import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households with "Parcels/Owned Land" = Yes (su021 == 1)
    owned_land_households = df_su[df_su['su021'] == 1]['folio']

    # Merge with portad to get state information
    merged = pd.merge(df_portad[df_portad['folio'].isin(owned_land_households)],
                      df_crh[df_crh['folio'].isin(owned_land_households)],
                      on='folio')

    # Filter for valid crh04_2 values (total debts + interests in pesos)
    valid_debts = merged[merged['crh04_2'].notna()]

    # Group by state (ent) and calculate average debts
    state_avg = valid_debts.groupby('ent')['crh04_2'].agg(['mean', 'count']).reset_index()
    state_avg.columns = ['ent', 'avg_debts', 'household_count']

    # Filter states with average debts > 5000
    filtered_states = state_avg[state_avg['avg_debts'] > 5000]

    # Sort by average debts descending and take top 5
    top_states = filtered_states.sort_values('avg_debts', ascending=False).head(5)

    # Map state codes to names
    state_mapping = {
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

    top_states['state_name'] = top_states['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_states[['state_name', 'avg_debts', 'household_count']].rename(
        columns={'state_name': 'State', 'avg_debts': 'Average Debt', 'household_count': 'Household Count'}
    )

    return result