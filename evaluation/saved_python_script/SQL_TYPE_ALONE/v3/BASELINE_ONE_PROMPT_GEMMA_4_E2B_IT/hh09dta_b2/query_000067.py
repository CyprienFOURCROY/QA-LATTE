import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se_enriched = tables["ii_se_enriched"]

    # 1. Merge the tables on 'folio'
    df = pd.merge(df_portad, df_se_enriched, on='folio', how='inner')

    # 2. Filter for households where "Borrowed helped HH events" (se05_1a) is 'Borrowed' (value 1)
    df_borrowed = df[df['se05_1a'] == 1.0]

    # 3. Calculate the average "Age Interviewed" ('edad') for this group
    if not df_borrowed.empty:
        average_age = df_borrowed['edad'].mean()
    else:
        # Handle case where no households match the criteria, although unlikely given the dataset structure
        return pd.DataFrame({"State": [np.nan], "Count": [0]})

    # 4. Filter the original merged data for households whose "Age Interviewed" is greater than the average
    df_filtered = df[df['edad'] > average_age]

    # 5. Count the occurrences of "State" ('ent') in this filtered group
    state_counts = df_filtered['ent'].value_counts()

    # 6. Select the top 5 states
    top_5_states = state_counts.head(5)

    # Convert the result to the required DataFrame format
    result_df = top_5_states.reset_index()
    result_df.columns = ['State', 'Count']

    return result_df