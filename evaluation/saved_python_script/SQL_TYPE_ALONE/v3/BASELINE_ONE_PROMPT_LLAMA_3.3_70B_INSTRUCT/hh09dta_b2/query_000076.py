import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_ah, on='folio')

    # Filter the merged dataframe to only include rows where 'ah03a' is 1 (HHM owns living house)
    filtered_df = merged_df[merged_df['ah03a'] == 1]

    # Group the filtered dataframe by 'ent' (State) and count the number of households
    state_counts = filtered_df['ent'].value_counts()

    # Filter the state counts to only include states with at least 5 households
    state_counts = state_counts[state_counts >= 5]

    # Get the top 5 states with the highest number of households
    top_states = state_counts.nlargest(5)

    # Create a new dataframe with the top states, their counts, and the number of households and average age
    result_df = pd.DataFrame({
        'State': top_states.index,
        'Number of Households with HHM owns living house': top_states.values,
        'Number of Households': merged_df.groupby('ent')['folio'].count()[top_states.index],
        'Average Age Interviewed': merged_df.groupby('ent')['edad'].mean()[top_states.index]
    })

    return result_df