import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (1)
    nna_filtered = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get age and state
    merged = pd.merge(nna_filtered, df_portad, on='folio', how='inner')

    # Filter for age >= 30
    merged = merged[merged['edad'] >= 30.0]

    # Merge with crh to get debt information
    merged = pd.merge(merged, df_crh, on='folio', how='inner')

    # Filter for Total debts + interests is "Value" (1) and value > 0
    crh_filtered = df_crh[(df_crh['crh04_1'] == 1.0) & (df_crh['crh04_2'] > 0.0)]
    merged = pd.merge(merged, crh_filtered[['folio', 'crh04_2']], on='folio', how='inner')

    # Group by state and calculate average debt and count
    result = merged.groupby('ent').agg(
        avg_debt=('crh04_2_y', 'mean'),
        count=('crh04_2_y', 'size')
    ).reset_index()

    # Sort by average debt descending
    result = result.sort_values('avg_debt', ascending=False)

    # Get top 10 states
    top_10 = result.head(10)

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

    top_10['state_name'] = top_10['ent'].map(state_mapping)

    # Select and rename columns for final output
    final_result = top_10[['state_name', 'avg_debt', 'count']].rename(
        columns={'state_name': 'State', 'avg_debt': 'Average Debt', 'count': 'Number of Households'}
    )

    return final_result