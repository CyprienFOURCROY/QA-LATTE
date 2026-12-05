import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge portad (with state info) and vlh (with robbery data)
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Calculate average robbery count since 2005 by state, ignoring NaN
    avg_robbery_by_state = merged.groupby('ent')['vlh18a'].mean().reset_index()

    # Sort by average robbery count descending and take top 5
    top5_states = avg_robbery_by_state.sort_values('vlh18a', ascending=False).head(5)

    # Rename columns for clarity
    result = top5_states.rename(columns={'ent': 'state', 'vlh18a': 'avg_robbery_since_2005'})

    return result