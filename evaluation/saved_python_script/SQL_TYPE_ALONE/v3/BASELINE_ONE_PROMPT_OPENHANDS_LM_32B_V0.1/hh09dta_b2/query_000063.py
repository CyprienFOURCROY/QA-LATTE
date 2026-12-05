import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Filter households in Jalisco with age > 30
    jalisco_households = df_portad[(df_portad["ent"] == 14) & (df_portad["edad"] > 30)]

    # Merge with vlh table to get robbery information
    merged_df = jalisco_households.merge(df_vlh, on="folio")

    # Calculate the average number of robberies since 2005 for filtered households
    avg_robberies_since_2005 = merged_df["vlh18a"].mean()

    # Filter households with more robberies than the average
    filtered_households = merged_df[merged_df["vlh18a"] > avg_robberies_since_2005]

    # Merge with in table to get income information
    final_df = filtered_households.merge(df_in, on="folio")

    # Calculate the average age and average amount received from other government programs
    avg_age = final_df["edad"].mean()
    avg_other_gov_income = final_df["in02a10"].mean()

    # Return the results in a DataFrame
    return pd.DataFrame({
        "average_age": [avg_age],
        "average_other_gov_income": [avg_other_gov_income]
    })