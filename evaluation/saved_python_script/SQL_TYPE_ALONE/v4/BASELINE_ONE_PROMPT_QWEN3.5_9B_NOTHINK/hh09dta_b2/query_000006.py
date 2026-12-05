import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Map folio to data
    df_portad['folio'] = df_portad['folio'].astype(str)
    df_su['folio'] = df_su['folio'].astype(str)
    df_ah['folio'] = df_ah['folio'].astype(str)
    df_se['folio'] = df_se['folio'].astype(str)

    # Merge all tables on folio
    df = df_portad.merge(df_su, on='folio', how='inner')
    df = df.merge(df_ah, on='folio', how='inner')
    df = df.merge(df_se, on='folio', how='inner')

    # Filter conditions
    # 1. "Last 5 years HH: unemployment/failure com HHM" is "No" -> se01c == 3
    # 2. "HHM use a plot/land for showing/farming/vegetable" is "Yes" -> su01 == 1
    # 3. "HHM owns domestic appliance?" is "Yes" -> ah03g == 1
    mask = (df['se01c'] == 3) & (df['su01'] == 1) & (df['ah03g'] == 1)
    df_filtered = df[mask].copy()

    # Calculate average age for households where "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    # se01c == 1
    df_yes_unemployment = df[df['se01c'] == 1]
    avg_age_yes = df_yes_unemployment['edad'].mean()

    # Filter for age > average
    df_final = df_filtered[df_filtered['edad'] > avg_age_yes].copy()

    # Sort by Age Interviewed descending and take top 10
    df_result = df_final.sort_values(by='edad', ascending=False).head(10)

    # Select required columns
    result_cols = ['folio', 'edad', 'su01', 'ah03g', 'se01c']
    df_output = df_result[result_cols].copy()

    # Rename columns to match request
    df_output = df_output.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'su01': 'HHM use a plot/land for showing/farming/vegetable',
        'ah03g': 'HHM owns domestic appliance?',
        'se01c': 'Last 5 years HH: unemployment/failure com HHM'
    })

    return df_output