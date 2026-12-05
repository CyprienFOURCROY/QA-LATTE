import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # 1. Merge the tables on 'folio' to link state information with asset information
    df_merged = pd.merge(df_portad, df_ah_enriched, on='folio', how='inner')

    # 2. Filter the data: "Value electronic device?" is "Yes" (ah03e = 1) and value > 0
    # Note: DTypes for ah03e are float32, so comparison with 1 is appropriate.
    df_filtered = df_merged[
        (df_merged['ah03e'] == 1) & 
        (df_merged['ah04e_2'] > 0)
    ].copy()

    # 3. Group by State ('ent') and calculate required statistics
    state_stats = df_filtered.groupby('ent').agg(
        average_value=('ah04e_2', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # 4. Apply intermediate filtering:
    # a) at least 3 of these households (count >= 3)
    # b) average "Value electronic device" is greater than 1000 (average_value > 1000)
    df_filtered_stats = state_stats[
        (state_stats['count'] >= 3) & 
        (state_stats['average_value'] > 1000)
    ]

    # 5. Sort and select the top 10 based on average "Value electronic device"
    df_result = df_filtered_stats.sort_values(by='average_value', ascending=False).head(10)

    # Select final output columns
    return df_result[['ent', 'average_value', 'count']]