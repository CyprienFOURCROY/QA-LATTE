import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two tables on 'folio' to link household information (State) with asset values
    merged_df = pd.merge(df_portad[['folio', 'ent']], df_ah[['folio', 'ah04a_2']], on='folio', how='inner')

    # Filter out rows where 'ah04a_2' is missing (NaN)
    df_valid = merged_df.dropna(subset=['ah04a_2'])

    # Group by 'ent' (State) and find the maximum 'ah04a_2' (Value living house)
    max_values = df_valid.groupby('ent')['ah04a_2'].max().reset_index()
    max_values.rename(columns={'ah04a_2': 'max_value_living_house'}, inplace=True)

    # Sort by the maximum value in descending order
    max_values_sorted = max_values.sort_values(by='max_value_living_house', ascending=False)

    # Select the top 5 states
    result = max_values_sorted.head(5)

    return result