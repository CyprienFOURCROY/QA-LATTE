import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_in, on='folio', how='inner')
    merged = pd.merge(merged, df_crh, on='folio', how='inner')

    # Filter for households with recorded answer to "Total income received other nonlabor income?"
    # This corresponds to in01k_1 == 1 (Value in pesos) and in01k_21 not null
    filtered = merged[(merged['in01k_1'] == 1) & (~merged['in01k_21'].isna())]

    # Group by state (ent) and calculate:
    # 1. Average of "Value pesos total debts + interests" (crh04_2)
    # 2. Count of households with recorded answer to "Total income received other nonlabor income?"
    grouped = filtered.groupby('ent').agg(
        avg_debts_interests=('crh04_2', 'mean'),
        count_nonlabor_income=('in01k_21', 'count')
    ).reset_index()

    # Filter groups where avg_debts_interests > 10000 and count_nonlabor_income > 20
    result = grouped[
        (grouped['avg_debts_interests'] > 10000) &
        (grouped['count_nonlabor_income'] > 20)
    ]

    # Sort by avg_debts_interests descending
    result = result.sort_values('avg_debts_interests', ascending=False)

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

    result['State'] = result['ent'].map(state_mapping)

    # Select and rename columns for final output
    final_result = result[['State', 'avg_debts_interests', 'count_nonlabor_income']].rename(
        columns={
            'State': 'State',
            'avg_debts_interests': 'Average Value pesos total debts + interests',
            'count_nonlabor_income': 'Number of households with recorded answer to Total income received other nonlabor income?'
        }
    )

    return final_result