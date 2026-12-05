import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households that received Liconsa Milk
    liconsa_milk_yes = df_in[df_in["in03a"] == 1]

    # Filter households that did not receive Liconsa Milk
    liconsa_milk_no = df_in[df_in["in03a"] == 3]

    # Compute average amount received directly Other Government Program for households that did not receive Liconsa Milk
    avg_other_gov_program = liconsa_milk_no["in02a10"].mean(skipna=True)

    # Filter households that received Liconsa Milk and have amount received directly Other Government Program greater than the average
    liconsa_milk_yes = liconsa_milk_yes[liconsa_milk_yes["in02a10"] > avg_other_gov_program]

    # Sort households by amount received directly Other Government Program in descending order
    liconsa_milk_yes = liconsa_milk_yes.sort_values(by="in02a10", ascending=False)

    # Select top 5 households
    top_households = liconsa_milk_yes.head(5)

    # Select Household ID and amount received directly Other Government Program
    result = top_households[["folio", "in02a10"]]

    return result