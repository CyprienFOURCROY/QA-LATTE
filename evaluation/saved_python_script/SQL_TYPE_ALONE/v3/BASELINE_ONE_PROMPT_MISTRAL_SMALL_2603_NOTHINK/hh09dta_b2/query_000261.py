import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    crh_filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    vlh_filtered = df_vlh[df_vlh['vlh04'].isin([3.0, 4.0])]

    # Merge the filtered dataframes on 'folio'
    merged = pd.merge(crh_filtered, vlh_filtered, on='folio', how='inner')

    # Merge with portad to get 'edad' and 'ent'
    merged = pd.merge(merged, df_portad, on='folio', how='inner')

    # Calculate average age by state
    result = merged.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    result.columns = ['ent', 'avg_age', 'count']

    # Filter states where average age > 45
    result = result[result['avg_age'] > 45]

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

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

    result['state_name'] = result['ent'].map(state_mapping)
    result = result[['state_name', 'avg_age', 'count']]
    result.columns = ['State', 'Average Age Interviewed', 'Number of Households']

    return result