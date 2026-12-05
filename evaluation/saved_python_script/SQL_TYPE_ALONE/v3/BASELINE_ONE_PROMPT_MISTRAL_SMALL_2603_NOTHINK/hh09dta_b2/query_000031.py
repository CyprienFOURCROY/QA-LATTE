import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge portad and vlh on folio
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Calculate average "Total times entered rob house/business/parcel since 2005" (vlh18a) by state
    # Group by state (ent) and calculate mean of vlh18a, ignoring NaN
    state_stats = merged.groupby('ent').agg(
        avg_robberies_since_2005=('vlh18a', lambda x: x.mean(skipna=True)),
        avg_age=('edad', 'mean'),
        num_households=('folio', 'nunique')
    ).reset_index()

    # Filter states where avg_robberies_since_2005 > 0.05
    filtered = state_stats[state_stats['avg_robberies_since_2005'] > 0.05]

    # Sort by avg_robberies_since_2005 descending
    result = filtered.sort_values('avg_robberies_since_2005', ascending=False)

    # Map state numbers to names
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

    # Select and order columns for output
    final_result = result[['State', 'avg_robberies_since_2005', 'avg_age', 'num_households']]

    return final_result