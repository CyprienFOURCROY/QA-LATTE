import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]

    # 1. Filter households where "Result Interview" (rel) is 20
    filtered_df = df_portad[df_portad['rel'] == 20]

    # 2. Group by "State" (ent) and calculate the average "Age Interviewed" (edad)
    avg_ages = filtered_df.groupby('ent')['edad'].mean()

    # 3. Convert the resulting Series to a DataFrame
    result_df = avg_ages.reset_index()
    result_df.columns = ['State', 'Average Age Interviewed']

    # 4. Sort the results from highest to lowest average age
    result_df = result_df.sort_values(by='Average Age Interviewed', ascending=False)

    return result_df