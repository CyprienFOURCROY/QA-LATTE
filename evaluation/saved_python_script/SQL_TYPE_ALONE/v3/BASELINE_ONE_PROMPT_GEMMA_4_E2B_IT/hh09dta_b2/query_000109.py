import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two tables on household ID (folio) and individual ID (ls)
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])

    # Filter for households where "HHM owns living house?" is "Yes" (ah03a == 1)
    households_with_living_house = merged_df[merged_df['ah03a'] == 1.0]

    # Calculate the average 'edad' grouped by 'ent' (State)
    average_age_by_state = households_with_living_house.groupby('ent')['edad'].mean()

    # Convert the resulting Series to a DataFrame
    return pd.DataFrame(average_age_by_state).reset_index()