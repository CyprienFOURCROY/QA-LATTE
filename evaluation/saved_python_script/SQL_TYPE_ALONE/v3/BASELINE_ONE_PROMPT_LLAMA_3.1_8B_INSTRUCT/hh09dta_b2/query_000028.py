import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "No" and 
    # whose "Amount received directly Other Government Program" is greater than 0
    filtered_households = df_ah[(df_ah["ah03d"] == 3) & (df_in["in02a10_1"] == 1) & (df_in["in02a10_2"] > 0)]

    # Merge the filtered households with the portad table to get the "State" and "Age Interviewed"
    merged_households = pd.merge(filtered_households, df_portad, on=["folio", "ls"])

    # Group the merged households by "State" and calculate the average "Age Interviewed"
    avg_age_by_state = merged_households.groupby("ent")["edad"].mean().reset_index()

    # Find the minimum number of households across all states
    min_households = avg_age_by_state["edad"].count()

    # Filter the average age by state to only include states with at least the minimum number of households
    filtered_avg_age_by_state = avg_age_by_state[avg_age_by_state["edad"].count() >= min_households]

    # Sort the filtered average age by state in descending order and select the top 5
    top_5_states = filtered_avg_age_by_state.nlargest(5, "edad")

    # Return the top 5 states with their average age and the number of households
    return top_5_states[["ent", "edad", "edad.count()"]].rename(columns={"edad.count()": "number_of_households"})