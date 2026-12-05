import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    # Filter households where family/friend robbed in last 5 years is "Yes" (1)
    robbed_5y = df_vlh[df_vlh['vlh08a'] == 1.0]['folio'].unique()

    # Filter households where HHM use plot/land for farming is "Yes" (1)
    farming_yes = df_su[df_su['su01'] == 1.0]['folio'].unique()

    # Get households that meet both conditions
    target_folios = set(robbed_5y) & set(farming_yes)

    # Merge with portad to get state and age
    merged = pd.merge(
        df_portad[df_portad['folio'].isin(target_folios)],
        df_vlh[df_vlh['folio'].isin(target_folios)],
        on='folio'
    )
    merged = pd.merge(
        merged,
        df_su[df_su['folio'].isin(target_folios)],
        on='folio'
    )

    # Group by state and calculate average age
    result = merged.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['state', 'average_age']

    # Get top 3 states by average age
    top3 = result.nlargest(3, 'average_age')

    return top3