import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where family/friend was robbed in last 5 years
    robbed_households = df_vlh[df_vlh['vlh08a'] == 1.0]['folio'].unique()

    # Merge with portad to get state and age information
    merged = pd.merge(
        df_portad[df_portad['folio'].isin(robbed_households)],
        df_vlh[df_vlh['folio'].isin(robbed_households)][['folio', 'vlh08a']],
        on='folio',
        how='inner'
    )

    # Filter for states with average age > 40
    state_stats = merged.groupby('ent').agg(
        count=('folio', 'count'),
        avg_age=('edad', 'mean')
    ).reset_index()

    filtered_states = state_stats[state_stats['avg_age'] > 40]

    # Get top 5 states by count
    top_states = filtered_states.nlargest(5, 'count')

    # Prepare result
    result = top_states[['ent', 'count', 'avg_age']].rename(
        columns={'ent': 'State', 'count': 'Number of Households', 'avg_age': 'Average Age Interviewed'}
    )

    return result