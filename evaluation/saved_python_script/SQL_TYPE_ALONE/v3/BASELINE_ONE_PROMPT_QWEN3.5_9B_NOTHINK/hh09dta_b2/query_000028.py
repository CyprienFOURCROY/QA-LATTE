import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where "HHM owns motor vehicle?" is "No"
    # In ii_ah, column ah03d represents this. Values: 1=Yes, 3=No.
    mask_ah = df_ah['ah03d'] == 3.0

    # Filter households where "Amount received directly Other Government Program" > 0
    # In ii_in, column in02a10 represents this.
    mask_in = df_in['in02a10'] > 0.0

    # Merge tables on 'folio' to combine conditions
    df_merged = df_portad.merge(df_ah[['folio', 'ah03d']], on='folio', how='inner')
    df_merged = df_merged.merge(df_in[['folio', 'in02a10']], on='folio', how='inner')

    # Apply both filters
    df_filtered = df_merged[mask_ah & mask_in]

    if df_filtered.empty:
        return pd.DataFrame({"state": [], "avg_age": [], "count": []})

    # Group by 'ent' (State)
    grouped = df_filtered.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()

    # Calculate the minimum count across all states
    min_count = grouped['count'].min()

    # Filter groups where count >= min_count
    # The problem asks for states whose number of households is "at least the minimum"
    # This implies we keep all states that have count >= min_count.
    # Since min_count is the minimum of the set, all states in the set satisfy this condition.
    # However, if there are multiple states with the same minimum count, they are all included.
    # The phrasing "whose number of such households is at least the minimum... of the number of their households"
    # simply means filter for count >= min_count. Since min_count is the floor, this includes everyone.
    # Perhaps the intent is to exclude states with count < min_count if there were any, but by definition there are none.
    # Let's re-read carefully: "Which 5 values of "State" occurring among these households whose number of such households is at least the minimum... have the highest average..."
    # This is a bit tautological. It likely means: Consider the set of states. Find the minimum count in this set.
    # Then select the top 5 states by avg_age from this set (which includes all states since all counts >= min).
    # Wait, maybe it implies filtering out states with count < min_count? But no state has count < min_count.
    # Is it possible the question implies a threshold? "at least the minimum" is always true for the minimum.
    # Maybe it means "at least the minimum count observed"? Yes, that's what I have.
    # So we just take the top 5 by avg_age.

    # Sort by avg_age descending
    grouped = grouped.sort_values('avg_age', ascending=False)

    # Select top 5
    result = grouped.head(5)

    # Rename columns to match expected output format if necessary, but usually just return the dataframe
    # The question asks for "Which 5 values of State... also give that average, and the number"
    # So columns should be state, avg_age, count.
    
    return result