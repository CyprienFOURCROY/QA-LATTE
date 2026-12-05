import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    yes_liconsa_milk = df_in[df_in['in03a'] == 1]

    # Filter households where "Last 12 months received Liconsa Milk?" is "No"
    no_liconsa_milk = df_in[df_in['in03a'] == 3]

    # Compute average "Amount received directly Other Government Program" for households where "Last 12 months received Liconsa Milk?" is "No"
    avg_other_program = no_liconsa_milk['in02a10'].mean()

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes" and "Amount received directly Other Government Program" is greater than the average
    filtered_households = yes_liconsa_milk[yes_liconsa_milk['in02a10'] > avg_other_program]

    # Sort the filtered households by "Amount received directly Other Government Program" in descending order and select the top 5
    top_5_households = filtered_households.sort_values(by='in02a10', ascending=False).head(5)

    # Merge the top 5 households with the ii_inr table to get the "Household ID"
    result = pd.merge(top_5_households, df_inr[['folio', 'ls']], on='folio', how='left')

    # Select the "Household ID" and "Amount received directly Other Government Program" columns
    result = result[['folio', 'in02a10']]

    return result