import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Group by 'State' and find the maximum 'Age Interviewed' for each group
    max_age_by_state = df_portad.groupby('ent')['edad'].max().reset_index()

    # Merge the maximum 'Age Interviewed' with the 'State' values from the original table
    max_age_by_state = pd.merge(max_age_by_state, df_portad[['ent', 'folio']], on='ent')

    # Group by 'State' and find the maximum 'Age Interviewed' across all households
    max_age_by_state = max_age_by_state.groupby('ent')['edad'].max().reset_index()

    # Merge the maximum 'Age Interviewed' with the 'State' values from the original table
    max_age_by_state = pd.merge(max_age_by_state, df_portad[['ent', 'folio']], on='ent')

    # Sort the 'State' values by their maximum 'Age Interviewed' in descending order
    max_age_by_state = max_age_by_state.sort_values(by='edad', ascending=False)

    # Select the top 5 'State' values with the highest maximum 'Age Interviewed'
    max_age_by_state = max_age_by_state.head(5)

    # Return the top 5 'State' values with their corresponding maximum 'Age Interviewed'
    return max_age_by_state