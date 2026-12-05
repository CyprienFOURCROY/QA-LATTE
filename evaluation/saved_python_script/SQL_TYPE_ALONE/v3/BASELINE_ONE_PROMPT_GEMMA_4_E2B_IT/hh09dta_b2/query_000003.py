import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # 1. Merge the tables
    df_merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    df_merged = pd.merge(df_merged, df_inr, on=['folio', 'ls'])

    # 2. Filter for households where "HHM owns/shares non-ag business" is "Yes" (ah03n=1)
    # AND "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a=1)
    filtered_df = df_merged[
        (df_merged['ah03n'] == 1) & 
        (df_merged['inr02a'] == 1)
    ].copy()

    if filtered_df.empty:
        return pd.DataFrame({"State": [], "Average Age Interviewed": []})

    # 3. Calculate the average "Age Interviewed" (edad) over all these households
    overall_avg_age = filtered_df['edad'].mean()

    # 4. Group by State (ent) and calculate the average "Age Interviewed"
    state_avg_age = filtered_df.groupby('ent')['edad'].mean().reset_index()
    state_avg_age.rename(columns={'edad': 'Average Age Interviewed'}, inplace=True)

    # 5. Filter states whose average age is greater than the overall average age
    high_avg_age_states = state_avg_age[state_avg_age['Average Age Interviewed'] > overall_avg_age]

    # 6. Sort by average age descending and select the top 10
    result = high_avg_age_states.sort_values(
        by='Average Age Interviewed', ascending=False
    ).head(10)

    return result