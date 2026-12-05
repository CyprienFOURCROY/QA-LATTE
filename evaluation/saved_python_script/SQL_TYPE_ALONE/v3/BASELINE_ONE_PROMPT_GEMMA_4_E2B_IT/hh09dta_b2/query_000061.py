import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # 1. Merge ii_portad and ii_ah on folio and ls
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # 2. Filter households where "Value electronic device?" (ah04e_1) is "Yes" (1)
    filtered_df = merged_df[merged_df['ah04e_1'] == 1].copy()

    # 3. Group by State ('ent') and calculate count and average 'edad'
    state_stats = filtered_df.groupby('ent').agg(
        count=('edad', 'size'),
        average_age=('edad', 'mean')
    ).reset_index()

    # 4. Filter states that have at least 50 households
    filtered_states = state_stats[state_stats['count'] >= 50]

    # 5. Sort by average age descending and select the top 10
    top_10_states = filtered_states.sort_values(by='average_age', ascending=False).head(10)

    # Prepare the final output
    result = top_10_states[['ent', 'average_age']].rename(columns={'ent': 'State', 'average_age': 'Average Age Interviewed'})

    return result