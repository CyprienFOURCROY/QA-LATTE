import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where "Value wash machine/stove?" is "Yes" (ah03f == 1)
    mask_ah03f = df_ah['ah03f'] == 1.0
    df_ah_filtered = df_ah[mask_ah03f]

    # Filter households where "Last 12 months HHM produce/sell crafts" is "Yes" (inr02f == 1)
    mask_inr02f = df_inr['inr02f'] == 1.0
    df_inr_filtered = df_inr[mask_inr02f]

    # Filter households where "Amount received directly PROCAMPO" is greater than 0 (in02a2 > 0)
    mask_in02a2 = df_in['in02a2'] > 0
    df_in_filtered = df_in[mask_in02a2]

    # Filter households where "Last 12 months number non-ag business owned/shared" is at least 1 (nna02 >= 1)
    mask_nna02 = df_nna['nna02'] >= 1.0
    df_nna_filtered = df_nna[mask_nna02]

    # Merge filtered tables on 'folio'
    merged = df_ah_filtered.merge(df_inr_filtered, on='folio', how='inner') \
                          .merge(df_in_filtered, on='folio', how='inner') \
                          .merge(df_nna_filtered, on='folio', how='inner')

    # Merge with ii_portad to get 'ent' (state) information
    final_df = merged.merge(df_portad, on='folio', how='inner')

    # Count households per state
    state_counts = final_df['ent'].value_counts().reset_index()
    state_counts.columns = ['State', 'Count']

    # Filter states with at least 2 households
    state_counts_filtered = state_counts[state_counts['Count'] >= 2]

    # Get top 10 states by count
    top_10_states = state_counts_filtered.head(10)

    return top_10_states