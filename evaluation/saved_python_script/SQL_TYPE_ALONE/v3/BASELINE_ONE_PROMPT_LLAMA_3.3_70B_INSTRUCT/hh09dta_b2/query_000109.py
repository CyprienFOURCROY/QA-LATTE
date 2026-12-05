import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Merge the two dataframes on 'folio' and 'ls'
    merged_df = pd.merge(df_ah, df_portad, on=['folio', 'ls'])

    # Filter the merged dataframe for households where the answer to "HHM owns living house?" is "Yes"
    filtered_df = merged_df[merged_df['ah03a'] == 1.0]

    # Group the filtered dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    avg_age_by_state = filtered_df.groupby('ent')['edad'].mean().reset_index()

    return avg_age_by_state