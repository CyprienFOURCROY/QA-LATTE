import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households that received Liconsa Milk
    liconsa_milk_yes = df_portad[df_portad['in03a'] == 1]

    # Filter households that did not receive Liconsa Milk
    liconsa_milk_no = df_portad[df_portad['in03a'] == 3]

    # Compute average amount received directly Other Government Program for households that did not receive Liconsa Milk
    avg_other_gov_program = liconsa_milk_no['in02a10'].mean(skipna=True)

    # Filter households that received Liconsa Milk and have amount received directly Other Government Program greater than the average
    filtered_households = liconsa_milk_yes[(df_portad['in02a10'] > avg_other_gov_program) & (~df_portad['in02a10'].isna())]

    # Return the top 5 households with the highest amount received directly Other Government Program
    return filtered_households.nlargest(5, 'in02a10')[['folio', 'in02a10']]