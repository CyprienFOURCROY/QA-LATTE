import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_inr, on='folio')

    # Filter the merged dataframe to include only households that produce/sell dairy food
    dairy_producers = merged_df[merged_df['inr02a'] == 1]

    # Group the filtered dataframe by 'ent' (State) and count the number of households in each state
    state_counts = dairy_producers['ent'].value_counts()

    # Get the state with the highest number of households
    max_state = state_counts.idxmax()
    max_count = state_counts.max()

    return pd.DataFrame({"State": [max_state], "Count": [max_count]})