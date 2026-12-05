import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_vlh, on='folio', how='inner')
    merged = pd.merge(merged, df_ah, on=['folio', 'ls'], how='inner')

    # Filter for households where "Feel safe at home?" is "Unsafe" or "Very unsafe" (3 or 4)
    unsafe_safe = merged[merged['vlh04'].isin([3, 4])]

    # Filter for households where "HHM owns electronic device?" is "Yes" (1)
    has_electronic = unsafe_safe[unsafe_safe['ah03e'] == 1.0]

    # Calculate average "Number of times robbed in HH" (vlh13) by state (ent)
    result = has_electronic.groupby('ent')['vlh13'].mean().reset_index()

    # Sort by average and get top 3 states
    top3_states = result.nlargest(3, 'vlh13')

    return top3_states