import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households where Age Interviewed >= 25
    df_portad_filtered = df_portad[df_portad['edad'] >= 25]

    # Filter households where HHM owns motor vehicle is Yes (1)
    df_ah = tables["ii_ah"]
    df_ah_motor = df_ah[df_ah['ah03d'] == 1.0]

    # Merge with portad to get age >= 25 and motor vehicle owners
    merged_portad_ah = pd.merge(df_portad_filtered, df_ah_motor, on=['folio', 'ls'], how='inner')

    # Filter households where Last 12 months money owed credit/loans is "Value" (1)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with crh to get households with debt
    merged_all = pd.merge(merged_portad_ah, df_crh_filtered, on='folio', how='inner')

    # Group by state and calculate average debt value and count
    result = merged_all.groupby('ent').agg(
        avg_debt=('crh02_2', 'mean'),
        count=('crh02_2', 'size')
    ).reset_index()

    # Sort by average debt descending and take top 5
    result = result.sort_values('avg_debt', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={
        'ent': 'State',
        'avg_debt': 'Average Debt (pesos)',
        'count': 'Number of Households'
    })

    return result