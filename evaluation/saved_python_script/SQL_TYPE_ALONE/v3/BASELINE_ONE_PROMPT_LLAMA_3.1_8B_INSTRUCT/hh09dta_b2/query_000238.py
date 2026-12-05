import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 12 months HHM produce/sell dairy food" is "Yes" and whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    filtered_df = df_portad[(df_portad['ent'] == 20) & (df_in['inr02a'] == 1) & (df_se['se01c'] == 1)]

    # Compute the average "Age Interviewed" (computed over all these households)
    avg_age = filtered_df['edad'].mean()

    # Compute the total number of these households
    total_households = filtered_df.shape[0]

    # Compute the total number of these households with a recorded "Borrowed helped HH events"
    borrowed_households = filtered_df[filtered_df['se05_1a'] == 1].shape[0]

    # Return a pandas DataFrame with the results
    return pd.DataFrame({
        "average_age": [avg_age],
        "total_households": [total_households],
        "borrowed_households": [borrowed_households]
    })