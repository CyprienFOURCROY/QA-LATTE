import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns poultry (ah03m == 1) and Value poultry? (ah04m_1 == 1)
    df_poultry_owners = df_ah[(df_ah['ah03m'] == 1) & (df_ah['ah04m_1'] == 1)]

    # Filter households where Last 12 months received Liconsa Milk? (in03a == 1)
    df_licon = df_in[df_in['in03a'] == 1]

    # Merge to find the subset for average calculation
    # Join on folio
    df_calc = df_poultry_owners.merge(df_licon, on='folio', how='inner')

    # Calculate average Value poultry (ah04m_2) for this subset, ignoring missing values
    avg_poultry_value = df_calc['ah04m_2'].mean()

    # Filter the main poultry owners subset where Value poultry (ah04m_2) > average
    df_filtered = df_poultry_owners[df_poultry_owners['ah04m_2'] > avg_poultry_value]

    # Merge with portad to get State (ent)
    df_final = df_filtered.merge(df_portad, on='folio', how='inner')

    # Group by State (ent) and calculate average Value poultry and count
    result = df_final.groupby('ent', as_index=False).agg(
        avg_value_poultry=('ah04m_2', 'mean'),
        count=('folio', 'count')
    )

    # Sort by average value poultry descending and take top 10
    result = result.sort_values('avg_value_poultry', ascending=False).head(10)

    # Rename 'ent' to 'state'
    result = result.rename(columns={'ent': 'state'})

    return result