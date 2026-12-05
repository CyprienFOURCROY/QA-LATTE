import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households where Result Interview (rel) is 20
    # Note: The sample shows 'rel' as 20.0, so we filter for 20.0
    df_filtered = df_portad[df_portad['rel'] == 20.0]

    # Filter households where Last 12 months HHM produce/sell dairy food (inr02a) is "Yes" (1)
    # We join with ii_inr on 'folio'
    df_joined = df_filtered.merge(df_inr, on='folio', how='inner')
    df_joined = df_joined[df_joined['inr02a'] == 1.0]

    # Filter households where HHM owns living house? (ah03a) is "Yes" (1)
    # We join with ii_ah on 'folio'
    df_final = df_joined.merge(df_ah, on='folio', how='inner')
    df_final = df_final[df_final['ah03a'] == 1.0]

    # Map 'ent' (State) to names for clarity, though the question asks for values of "State"
    # The metadata lists numeric codes. We will use the numeric codes as the "values" unless specified otherwise.
    # The question asks for "Which 5 values of 'State'". The column is 'ent'.
    # We will group by 'ent'.

    # Calculate average age and count for each state
    state_stats = df_final.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Filter groups with at least 5 households
    state_stats = state_stats[state_stats['count'] >= 5]

    # Sort by average age descending
    state_stats = state_stats.sort_values('avg_age', ascending=False)

    # Select top 5
    top_5 = state_stats.head(5)

    # Select columns: State (ent), average age, number of households
    result = top_5[['ent', 'avg_age', 'count']]
    result.columns = ['State', 'average_age', 'num_households']

    return result