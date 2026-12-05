import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]

    # Step 1: Identify households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes" (vlh08a == 1)
    # We filter out NaN values implicitly by using boolean indexing on the column.
    df_filtered_for_avg = df_vlh[df_vlh['vlh08a'] == 1].copy()

    # Step 2: Calculate the average "Age in which he arrived in house?" (vlh03) for this group
    avg_age = df_filtered_for_avg['vlh03'].mean()

    # Handle case where average_age might be NaN (if the filtered group is empty)
    if pd.isna(avg_age):
        # If no households match the criteria for the average, return an empty result
        return pd.DataFrame({'Household ID': [], 'Feel safe at home?': [], 'Age in which he arrived in house?': []})

    # Step 3: Filter the main dataset based on the required criteria
    
    # Criterion A: "Feel safe at home?" (vlh04) is "Unsafe" (3) or "Very unsafe" (4)
    safety_condition = (df_vlh['vlh04'].isin([3, 4]))
    
    # Criterion B: "Age in which he arrived in house?" (vlh03) is less than the calculated average
    age_condition = (df_vlh['vlh03'] < avg_age)
    
    # Apply both filters
    result_df = df_vlh[safety_condition & age_condition]

    # Step 4: Extract the required columns
    output = result_df[['folio', 'vlh04', 'vlh03']].copy()
    
    # Rename columns for clarity based on the request
    output.rename(columns={
        'folio': 'Household ID',
        'vlh04': 'Feel safe at home?',
        'vlh03': 'Age in which he arrived in house?'
    }, inplace=True)

    return output