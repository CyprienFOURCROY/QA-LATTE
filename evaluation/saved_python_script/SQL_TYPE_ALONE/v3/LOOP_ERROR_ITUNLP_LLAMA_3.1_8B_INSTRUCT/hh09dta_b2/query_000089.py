import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]

    # Filter households with "Result Interview" equal to 20
    filtered_df = df_portad[df_portad["rel"] == 20]

    # Merge the filtered households with the ii_inr table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by="edad", ascending=False)

    return sorted_df