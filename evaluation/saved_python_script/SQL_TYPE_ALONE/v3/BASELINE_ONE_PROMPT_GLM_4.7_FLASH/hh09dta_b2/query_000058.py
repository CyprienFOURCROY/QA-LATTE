import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter ii_ah: Individual ID is 01 AND owns living house (Yes = 1.0)
    df_ah_filtered = df_ah[(df_ah['ls'] == '01') & (df_ah['ah03a'] == 1.0)][['folio', 'ls']]

    # Filter ii_crh: Last 12 months money owed credit/loans is Value (1.0)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1.0][['folio']]

    # Merge conditions: Household must satisfy both
    df_cond = pd.merge(df_ah_filtered, df_crh_filtered, on='folio', how='inner')

    # Merge with ii_portad to get Age and State
    # We need to ensure the individual ID is 01 (already checked in df_ah_filtered)
    # but we need the specific row from portad for age/state.
    df_final = pd.merge(df_cond, df_portad, on=['folio', 'ls'], how='inner')

    # Group by State (ent) and calculate mean age and count
    result = df_final.groupby('ent', as_index=False).agg(
        average_age=('edad', 'mean'),
        count=('ent', 'size')
    )

    # Sort by average age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={'ent': 'State', 'average_age': 'Average Age', 'count': 'Count'})

    return result