import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where Age Interviewed > 30
    df_portad_filtered = df_portad[df_portad['edad'] > 30]

    # Merge with ii_in to get Amount received directly Other Government Program
    merged_in = pd.merge(df_portad_filtered, df_in, on='folio', how='inner')
    merged_in = merged_in[merged_in['in02a10'] > 0]

    # Merge with ii_ah to get HHM owns motor car? and Value living house
    merged_ah = pd.merge(merged_in, df_ah, on=['folio', 'ls'], how='inner')
    merged_ah = merged_ah[merged_ah['ah03d1'] == 1]

    # Filter for valid Value living house (ah04a_2 not null and > 0)
    merged_ah = merged_ah[merged_ah['ah04a_2'].notna() & (merged_ah['ah04a_2'] > 0)]

    # Group by State (ent) and calculate average Value living house
    grouped = merged_ah.groupby('ent')['ah04a_2'].mean().reset_index()

    # Sort by average Value living house descending and take top 3
    top3 = grouped.sort_values('ah04a_2', ascending=False).head(3)

    return top3