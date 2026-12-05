import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter ii_ah: HHM owns living house? (Value 1)
    folios_house = df_ah[df_ah['ah03a'] == 1]['folio'].unique()

    # Filter ii_crh: Total debts + interests is Value (Value 1) AND Value > 5000
    folios_debt = df_crh[(df_crh['crh04_1'] == 1) & (df_crh['crh04_2'] > 5000)]['folio'].unique()

    # Find common households
    common_folios = set(folios_house).intersection(folios_debt)

    # Filter ii_portad for these households
    df_filtered = df_portad[df_portad['folio'].isin(common_folios)]

    # Group by State (ent) and calculate average age (edad)
    result = df_filtered.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['ent', 'average_age']

    # Sort by average_age descending and take top 5
    result = result.sort_values(by='average_age', ascending=False).head(5)

    return result