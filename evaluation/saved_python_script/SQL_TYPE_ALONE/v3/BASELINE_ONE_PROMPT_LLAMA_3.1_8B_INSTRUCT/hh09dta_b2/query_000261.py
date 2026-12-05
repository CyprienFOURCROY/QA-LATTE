import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value" and 
    # for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    filtered_df = df_crh[(df_crh["crh02_1"] == 1) & (df_crh["crh04_1"] == 1) & 
                         (df_vlh["vlh04"] == 3)]

    # Merge the filtered households with the "ii_portad" table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged households by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter the grouped households for which the average "Age Interviewed" is greater than 45
    filtered_grouped_df = grouped_df[grouped_df["edad"] > 45]

    # Sort the filtered grouped households by the average "Age Interviewed" in descending order
    sorted_df = filtered_grouped_df.sort_values(by="edad", ascending=False)

    # Select the top 5 households with the highest average "Age Interviewed"
    top_5_df = sorted_df.head(5)

    # Calculate the average "Age Interviewed" for each of the top 5 households
    top_5_df["average_age"] = top_5_df["edad"]

    # Return the top 5 households with their average "Age Interviewed"
    return top_5_df