import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_in, on='folio', how='inner')
    merged = merged.merge(df_crh, on='folio', how='inner')

    # Map 'ent' to state name
    merged['state_name'] = merged['ent'].map(state_map)

    # Filter for valid state names (in case of NaN or unexpected values)
    merged = merged.dropna(subset=['state_name'])

    # Calculate average "Value pesos total debts + interests" (crh04_2) per state
    # Ignore missing values (NaN)
    avg_debts = merged.groupby('state_name')['crh04_2'].mean()

    # Count households with an answer recorded to "Total income received other nonlabor income?" (in01k_1)
    # "Answer recorded" implies the value is not NaN.
    count_income = merged.groupby('state_name')['in01k_1'].notna().sum()

    # Create a dataframe with the metrics
    results = pd.DataFrame({
        'state_name': avg_debts.index,
        'avg_debts': avg_debts.values,
        'count_income': count_income.values
    })

    # Filter conditions:
    # 1. Average "Value pesos total debts + interests" > 10000
    # 2. Number of households with answer > 20
    filtered = results[
        (results['avg_debts'] > 10000) & 
        (results['count_income'] > 20)
    ]

    # Sort by average debts descending
    filtered = filtered.sort_values(by='avg_debts', ascending=False)

    # Select only the required columns for the final output
    # The question asks for "For each value of 'State'...", implying the state name should be the identifier.
    # It asks for the average and the count.
    final_df = filtered[['state_name', 'avg_debts', 'count_income']]

    return final_df