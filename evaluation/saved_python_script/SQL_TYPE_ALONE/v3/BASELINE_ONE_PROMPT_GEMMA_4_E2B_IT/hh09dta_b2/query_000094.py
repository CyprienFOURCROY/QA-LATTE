import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # 1. Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # 2. Join ii_portad and the filtered ii_nna on 'folio'
    df_merged = pd.merge(df_portad, df_nna_filtered[['folio']], on='folio', how='inner')

    # 3. Group by 'ent' (State) and calculate the average 'edad'
    avg_age_by_state = df_merged.groupby('ent')['edad'].mean().reset_index()

    # 4. Sort and select the top 5 states
    top_5_states = avg_age_by_state.sort_values(by='edad', ascending=False).head(5)

    return top_5_states