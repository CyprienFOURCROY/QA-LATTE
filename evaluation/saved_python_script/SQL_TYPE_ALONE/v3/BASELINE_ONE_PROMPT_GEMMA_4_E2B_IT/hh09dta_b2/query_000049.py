import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_nna_enriched = tables["ii_nna_enriched"]

    # 1. Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 = 1)
    df_nna_filtered = df_nna_enriched[df_nna_enriched['nna01'] == 1]

    # 2. Merge the filtered households with ii_portad to get 'edad' and 'ent'
    df_merged = pd.merge(
        df_portad,
        df_nna_filtered[['folio']],
        on='folio',
        how='inner'
    )

    # 3. Calculate the average 'edad' grouped by 'ent' (State)
    average_age_by_state = df_merged.groupby('ent')['edad'].mean()

    # Convert the resulting Series to a DataFrame as required
    return pd.DataFrame(average_age_by_state).reset_index()