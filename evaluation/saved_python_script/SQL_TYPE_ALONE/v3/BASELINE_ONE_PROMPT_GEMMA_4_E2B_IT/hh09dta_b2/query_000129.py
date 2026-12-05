import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # 1. Identify households where "HHM owns electronic device?" is "Yes" (ah03e == 1)
    df_electronic_owners = df_ah_enriched[df_ah_enriched['ah03e'] == 1]

    # Select relevant household IDs (folio and ls)
    df_filtered_ids = df_electronic_owners[['folio', 'ls']].drop_duplicates()

    # 2. Merge with ii_portad to get 'edad' (Age Interviewed) and 'ent' (State)
    df_merged = pd.merge(
        df_filtered_ids,
        df_portad[['folio', 'edad', 'ent']],
        on='folio',
        how='inner'
    )

    # 3. Group by 'ent' (State) and calculate the average of 'edad'
    average_age_by_state = df_merged.groupby('ent')['edad'].mean()

    # Return the result as a DataFrame
    return pd.DataFrame(
        {"average_age": [average_age_by_state.values]}
    )