import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where dairy food is produced/sold (inr02a == 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Filter households with credit/loans value (crh02_1 == 1)
    credit_loan_households = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge the two filtered datasets on folio (household ID)
    merged = pd.merge(dairy_producers, credit_loan_households, on='folio', how='inner')

    # Merge with portad to get state and age information
    result = pd.merge(merged, df_portad, on='folio', how='inner')

    # Group by state (ent) and count households, calculate average age
    grouped = result.groupby('ent').agg(
        num_households=('folio', 'nunique'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Sort by number of households descending and take top 5
    top5 = grouped.sort_values('num_households', ascending=False).head(5)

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

    top5['state_name'] = top5['ent'].map(state_mapping)

    # Select and rename columns for final output
    final_result = top5[['state_name', 'num_households', 'avg_age']].rename(
        columns={'state_name': 'State', 'num_households': 'Number of Households', 'avg_age': 'Average Age'}
    )

    return final_result