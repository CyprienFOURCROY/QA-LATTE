import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter ii_in for scholarship not progresa with value in pesos
    scholarship_filter = (df_in['in01b_1'] == 1)
    df_in_filtered = df_in[scholarship_filter]

    # Merge with ii_vlh to get 'vlh03' (Age in which he arrived in house)
    merged_vlh_in = pd.merge(df_vlh, df_in_filtered, on='folio', how='inner')
    merged_vlh_in = merged_vlh_in[(merged_vlh_in['vlh03'] >= 0) & (~merged_vlh_in['vlh03'].isna())]

    # Merge with ii_nna to get 'nna02' (Last 12 months number non-ag business owned/shared)
    merged_all = pd.merge(merged_vlh_in, df_nna, on='folio', how='inner')
    merged_all = merged_all[merged_all['nna02'] >= 1]

    # Group by 'ent' (State) and calculate required metrics
    grouped = merged_all.groupby('ent').agg(
        total_nna02=('nna02', 'sum'),
        avg_vlh03=('vlh03', 'mean')
    ).reset_index()

    # Filter groups where avg_vlh03 < 60 and total_nna02 > 0
    filtered_grouped = grouped[(grouped['avg_vlh03'] < 60) & (grouped['total_nna02'] > 0)]

    # Sort by total_nna02 descending and take top 10
    top_10 = filtered_grouped.sort_values('total_nna02', ascending=False).head(10)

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

    top_10['state_name'] = top_10['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_10[['state_name', 'total_nna02', 'avg_vlh03']].rename(
        columns={'state_name': 'State', 'total_nna02': 'Total Non-Ag Businesses', 'avg_vlh03': 'Average Age Arrived'}
    )

    return result