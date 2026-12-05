import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Calculate average age for households where furniture was produced/sold in last 12 months
    avg_age = df_portad[df_portad['folio'].isin(
        df_inr[df_inr['inr02g'] == 1]['folio']
    )]['edad'].mean()

    # Filter households where gangs/factions exist and age > avg_age
    result = df_portad[
        (df_portad['folio'].isin(df_vlh[df_vlh['vlh01b'] == 1]['folio'])) &
        (df_portad['edad'] > avg_age)
    ]

    # Merge with the other tables to get the required columns
    result = result.merge(
        df_vlh[['folio', 'vlh01b']],
        on='folio',
        how='left'
    ).merge(
        df_inr[['folio', 'inr02g']],
        on='folio',
        how='left'
    )

    # Sort by age descending and take top 4
    result = result.sort_values('edad', ascending=False).head(4)

    # Select and rename columns
    result = result[['folio', 'edad', 'vlh01b', 'inr02g']].rename(
        columns={
            'folio': 'Household ID',
            'edad': 'Age Interviewed',
            'vlh01b': 'District gather gangs/factions?',
            'inr02g': 'Last 12 months HHM produce/sell furniture'
        }
    )

    return result