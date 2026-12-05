import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # 1. Filter households where "HHM owns motor vehicle?" (ah03d) is "Yes" (1)
    df_motor_vehicle = df_ah_enriched[df_ah_enriched['ah03d'] == 1]

    # 2. Merge with ii_portad to get age and state
    df_filtered = pd.merge(
        df_motor_vehicle[['folio', 'ah03d']],
        df_portad[['folio', 'edad', 'ent']],
        on='folio',
        how='inner'
    )

    # 3. Calculate average age and count per state
    state_stats = df_filtered.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # 4. Sort and select the top 5 states by average age
    top_5_states = state_stats.sort_values(by='average_age', ascending=False).head(5)

    return top_5_states