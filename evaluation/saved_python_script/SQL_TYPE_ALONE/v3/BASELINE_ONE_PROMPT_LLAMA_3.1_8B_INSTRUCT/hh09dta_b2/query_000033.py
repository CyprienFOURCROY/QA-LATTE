import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "Yes" 
    # and whose "Total debts + interests" is "Value" and whose "Value pesos total debts + interests" is greater than 5000
    filtered_df = df_crh[(df_crh['crh04_1'] == 1) & (df_crh['crh04_2'] > 5000) & (df_ah['ah03a'] == 1)]

    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on='folio')

    # Group by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby('ent')['edad'].mean().reset_index()

    # Sort the groups by the average "Age Interviewed" in descending order and select the top 5
    sorted_df = grouped_df.sort_values(by='edad', ascending=False).head(5)

    return sorted_df