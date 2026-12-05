import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Step 1: Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a = 1)
    df_dairy = df_inr[df_inr['inr02a'] == 1].copy()

    # Step 2: Join with demographic data (ii_portad)
    df_merged = pd.merge(df_dairy, df_portad, on='folio', how='inner')

    # Step 3: Join with asset data (ii_ah)
    df_merged = pd.merge(df_merged, df_ah, on='folio', how='inner')

    # Filter out missing values for 'Value living house' (ah04a_2)
    df_merged_clean = df_merged.dropna(subset=['ah04a_2'])

    # Step 4 & 5: Group by State ('ent') and calculate metrics
    state_summary = df_merged_clean.groupby('ent').agg(
        avg_edad=('edad', 'mean'),
        max_value_living_house=('ah04a_2', 'max'),
        count=('folio', 'count')
    ).reset_index()

    # Step 6: Apply filtering criteria
    
    # Filter 1: maximum "Value living house" > 500000
    filtered_df = state_summary[state_summary['max_value_living_house'] > 500000]

    # Filter 2: average "Age Interviewed" > 35
    filtered_df = filtered_df[filtered_df['avg_edad'] > 35]

    # Filter 3: at least 10 households (count >= 10)
    filtered_df = filtered_df[filtered_df['count'] >= 10]

    # Sort by average age (descending) and select the top 5
    result = filtered_df.sort_values(by='avg_edad', ascending=False).head(5)

    # Prepare the final output format
    output = result[[
        'ent',
        'avg_edad',
        'max_value_living_house',
        'count'
    ]].rename(columns={
        'ent': 'State',
        'avg_edad': 'Average Age Interviewed',
        'max_value_living_house': 'Maximum Value Living House',
        'count': 'Number of Households'
    })

    return output