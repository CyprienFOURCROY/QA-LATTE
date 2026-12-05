import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Age Interviewed" is at least 25 and for which the answer to "HHM owns motor vehicle?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_portad.merge(df_in, on="folio")
    filtered_df = filtered_df.merge(df_crh, on="folio")
    filtered_df = filtered_df[(filtered_df["edad"] >= 25) & (filtered_df["ah03d"] == 1) & (filtered_df["crh02_1"] == 1)]

    # Group by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans" and the number of households
    grouped_df = filtered_df.groupby("ent")["crh02_2"].agg(["mean", "count"]).reset_index()

    # Filter out rows with missing values
    grouped_df = grouped_df.dropna()

    # Sort the grouped DataFrame by the average "Last 12 months money value in pesos owed credit/loans" in descending order
    grouped_df = grouped_df.sort_values(by="mean", ascending=False)

    # Select the top 5 rows
    top_5_df = grouped_df.head(5)

    return top_5_df