import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1
    filtered_crh = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(filtered_crh, df_portad, on='folio', how='inner')

    # Calculate average "Last 12 months money value in pesos owed credit/loans" (crh02_2) by state
    # Ignore missing values in crh02_2
    result = merged.groupby('ent').agg(
        average_debt=('crh02_2', lambda x: x.dropna().mean()),
        count=('crh02_2', lambda x: x.dropna().count())
    ).reset_index()

    # Filter states where average debt > 10000
    result = result[result['average_debt'] > 10000]

    # Sort by average_debt descending and take top 10
    result = result.sort_values('average_debt', ascending=False).head(10)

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
    result = result[['state_name', 'average_debt', 'count']]
    result.columns = ['State', 'Average Debt', 'Number of Households']

    return result