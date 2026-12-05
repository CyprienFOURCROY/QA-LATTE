import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_in[df_in["crh02_1"] == 1]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by="edad", ascending=False)

    # Select the top 5 values of "State" with the highest average "Age Interviewed"
    top_5_df = sorted_df.head(5)

    return top_5_df