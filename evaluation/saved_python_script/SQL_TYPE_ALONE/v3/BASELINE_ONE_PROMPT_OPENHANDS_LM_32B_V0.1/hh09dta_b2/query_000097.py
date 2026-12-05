import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    
    # Filter households that received Liconsa Milk
    liconsa_milk_yes = df_in[df_in["in03a"] == 1]
    
    # Filter households that did not receive Liconsa Milk
    liconsa_milk_no = df_in[df_in["in03a"] == 3]
    
    # Calculate the average amount received directly from Other Government Program for households that did not receive Liconsa Milk
    avg_other_gov_program = liconsa_milk_no["in02a10"].mean()
    
    # Filter households that received Liconsa Milk and have an amount received directly from Other Government Program greater than the average
    filtered_households = liconsa_milk_yes[liconsa_milk_yes["in02a10"] > avg_other_gov_program]
    
    # Sort the filtered households by the amount received directly from Other Government Program in descending order
    sorted_households = filtered_households.sort_values(by="in02a10", ascending=False)
    
    # Select the top 5 households
    top_5_households = sorted_households.head(5)
    
    # Create a DataFrame with the required columns
    result = top_5_households[["folio", "in02a10"]]
    
    return result