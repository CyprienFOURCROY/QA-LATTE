import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Result Interview" equal to 20
    filtered_df = df_in[df_in["rel"] == 20]

    # Group by "State" and count the number of households
    grouped_df = filtered_df.groupby("ent").size().reset_index(name="count")

    # Sort the grouped DataFrame by count in descending order and select the top 5
    top_5_df = grouped_df.sort_values(by="count", ascending=False).head(5)

    return top_5_df