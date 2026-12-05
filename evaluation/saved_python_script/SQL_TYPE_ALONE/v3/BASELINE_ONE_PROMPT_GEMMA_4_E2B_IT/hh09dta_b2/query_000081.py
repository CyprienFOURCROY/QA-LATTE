import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # 1. Filter households where "HHM owns living house?" (ah03a) is "No" (3)
    df_ah_no_house = df_ah[df_ah['ah03a'] == 3].copy()

    # 2. Merge with ii_portad to get age and state
    df_merged = pd.merge(
        df_ah_no_house,
        df_portad,
        on=['folio', 'ls']
    )

    # 3. Group by State ('ent') and calculate average Age Interviewed ('edad') and count
    state_stats = df_merged.groupby('ent')['edad'].agg(
        average_age='mean',
        count='count'
    ).reset_index()

    # 4. Filter for states with at least 20 households
    filtered_states = state_stats[state_stats['count'] >= 20]

    # 5. Sort by average age in descending order and select the top 5
    top_5_states = filtered_states.sort_values(by='average_age', ascending=False).head(5)

    # Prepare the final output
    result = top_5_states[['ent', 'average_age', 'count']]
    
    return result