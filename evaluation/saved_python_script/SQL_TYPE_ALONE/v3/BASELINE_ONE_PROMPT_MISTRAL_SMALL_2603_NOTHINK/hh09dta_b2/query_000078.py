import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households where:
    # 1. "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    # 2. "Last 12 months amount received scholarship not progresa?" is "Value in pesos" (in01b_1 == 1)
    # 3. "Last 12 months money value in pesos owed credit/loans" > 0 (crh02_2 > 0)
    filtered_crh = df_crh[(df_crh['crh02_1'] == 1) & (df_crh['crh02_2'] > 0)]
    filtered_in = df_in[df_in['in01b_1'] == 1]

    # Merge with portad to get state and age
    merged = pd.merge(filtered_crh, df_portad, on='folio')
    merged = pd.merge(merged, filtered_in, on='folio')

    # Group by state (ent) and calculate:
    # - total "Last 12 months money value in pesos owed credit/loans" (sum of crh02_2)
    # - average "Age Interviewed" (mean of edad)
    result = merged.groupby('ent').agg(
        total_credit_loans=('crh02_2', 'sum'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Filter states where average age > 40
    result = result[result['avg_age'] > 40]

    # Sort by total_credit_loans descending and take top 5
    result = result.sort_values('total_credit_loans', ascending=False).head(5)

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

    result['state_name'] = result['ent'].map(state_mapping)
    result = result[['state_name', 'total_credit_loans', 'avg_age']]

    return result