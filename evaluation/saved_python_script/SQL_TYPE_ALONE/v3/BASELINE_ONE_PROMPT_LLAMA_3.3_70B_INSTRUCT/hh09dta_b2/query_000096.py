import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the merged dataframe for households where the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = merged_df[(merged_df['vlh04'] == 3) | (merged_df['vlh04'] == 4)]

    # Group the unsafe households by 'ent' (State) and calculate the average 'edad' (Age Interviewed) and count of households
    state_avg_age = unsafe_households.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    # Filter the states with at least 20 households
    state_avg_age = state_avg_age[state_avg_age['count'] >= 20]

    # Sort the states by average age in descending order and select the top 5
    top_5_states = state_avg_age.sort_values(by='mean', ascending=False).head(5)

    # Rename the columns
    top_5_states = top_5_states.rename(columns={'ent': 'State', 'mean': 'Average Age', 'count': 'Number of Households'})

    return top_5_states