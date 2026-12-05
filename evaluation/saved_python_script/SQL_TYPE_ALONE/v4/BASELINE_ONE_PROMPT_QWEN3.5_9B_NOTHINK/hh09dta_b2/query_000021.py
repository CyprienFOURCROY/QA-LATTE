import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter 1: "Value wash machine/stove?" is "Yes"
    # Column: ah04f_1. Values: 1 (Yes), 8 (DK). We assume 1 is Yes.
    mask_ah = (df_ah['ah04f_1'] == 1)

    # Filter 2: "Last 12 months HHM produce/sell crafts" is "Yes"
    # Column: inr02f. Values: 1 (Yes), 3 (No).
    mask_inr = (df_inr['inr02f'] == 1)

    # Filter 3: "Amount received directly PROCAMPO" > 0
    # Column: in02a2.
    mask_in = (df_in['in02a2'] > 0)

    # Filter 4: "Last 12 months number non-ag business owned/shared" >= 1
    # Column: nna02.
    mask_nna = (df_nna['nna02'] >= 1)

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_ah, on='folio', how='inner')
    merged = merged.merge(df_inr, on='folio', how='inner')
    merged = merged.merge(df_in, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')

    # Apply all filters
    filtered = merged[mask_ah & mask_inr & mask_in & mask_nna]

    # Group by 'ent' (State) and count
    state_counts = filtered.groupby('ent').size().reset_index(name='count')

    # Filter states with at least 2 households
    state_counts = state_counts[state_counts['count'] >= 2]

    # Sort by count descending and take top 10
    top_10 = state_counts.sort_values('count', ascending=False).head(10)

    # Rename column 'ent' to 'State' for clarity in output, though the question asks for values of State
    # The question asks: "Which 10 values of 'State' ... have the highest number ... For each, also give that number."
    # So we return the state value and the count.
    result = top_10.rename(columns={'ent': 'State'})

    return result