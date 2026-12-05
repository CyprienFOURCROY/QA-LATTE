import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge tables on 'folio' and 'ls'
    merged = pd.merge(df_portad, df_in, on='folio', how='inner')
    merged = pd.merge(merged, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where "Amount received directly Other Government Program" > 0
    filtered = merged[merged['in02a10'] > 0]

    # Filter rows where "Value living house" is not missing
    filtered = filtered[filtered['ah04a_2'].notna()]

    # Group by 'ent' (State) and calculate average "Value living house"
    grouped = filtered.groupby('ent')['ah04a_2'].agg(['mean', 'count']).reset_index()

    # Filter states with average >= 50000
    filtered_states = grouped[grouped['mean'] >= 50000]

    # Sort by average descending and take top 5
    top_states = filtered_states.sort_values('mean', ascending=False).head(5)

    # Prepare the result DataFrame
    result = top_states[['ent', 'mean', 'count']].rename(
        columns={'ent': 'State', 'mean': 'Average_Value_Living_House', 'count': 'Number_of_Households'}
    )

    return result