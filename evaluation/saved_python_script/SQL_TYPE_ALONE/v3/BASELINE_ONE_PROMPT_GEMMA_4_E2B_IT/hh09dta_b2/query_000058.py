import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # 1. Filter ii_portad for Individual ID '01'
    df_portad = tables["ii_portad"]
    df_portad_filtered = df_portad[df_portad['ls'] == '01'].copy()

    # 2. Filter ii_crh for 'Last 12 months money owed credit/loans' == 'Value' (which is code 1)
    df_crh = tables["ii_crh"]
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1].copy()

    # 3. Filter ii_ah_enriched for Individual ID '01' and 'HHM owns living house?' == 'Yes' (which is code 1)
    df_ah_enriched = tables["ii_ah_enriched"]
    df_ah_enriched_filtered = df_ah_enriched[
        (df_ah_enriched['ls'] == '01') & 
        (df_ah_enriched['ah03a'] == 1)
    ].copy()

    # 4. Merge the filtered datasets on 'folio'
    merged_df = pd.merge(
        df_portad_filtered,
        df_crh_filtered,
        on='folio',
        how='inner'
    )
    merged_df = pd.merge(
        merged_df,
        df_ah_enriched_filtered,
        on='folio',
        how='inner'
    )

    # 5. Group by 'ent' (State) and calculate average 'edad' and count
    results = merged_df.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('edad', 'count')
    ).reset_index()

    # 6. Sort by average age descending and select top 5
    results_sorted = results.sort_values(by='average_age', ascending=False)
    top_5 = results_sorted.head(5)

    # Format the output
    output = top_5[['ent', 'average_age', 'count']]
    
    return output