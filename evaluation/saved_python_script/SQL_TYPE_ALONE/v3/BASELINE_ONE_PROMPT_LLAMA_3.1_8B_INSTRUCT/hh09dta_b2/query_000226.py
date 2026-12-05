import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households for which the answer to "Last 12 months received Liconsa Milk?" is "Yes" and whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_in.merge(df_nna, on="folio")
    filtered_df = filtered_df[(filtered_df["in03a"] == 1) & (filtered_df["nna01"] == 1)]

    # Calculate the average "Last 12 months number non-ag business owned/shared" of these households (ignoring missing values)
    avg_nna02 = filtered_df["nna02"].dropna().mean()

    # Filter households for which the average "Last 12 months number non-ag business owned/shared" is greater than 0.5
    filtered_df = filtered_df[filtered_df["nna02"].dropna().map(lambda x: np.nan if np.isnan(x) else x) > 0.5]

    # Group by "State" and calculate the average "Last 12 months number non-ag business owned/shared" and the number of households
    grouped_df = filtered_df.groupby("ent")["nna02"].agg(["mean", "count"]).reset_index()

    # Filter the top 2 values of "State" with the highest average "Last 12 months number non-ag business owned/shared"
    top_states = grouped_df.nlargest(2, "mean")

    # Create a new DataFrame with the average "Last 12 months number non-ag business owned/shared" and the number of households for each of the top 2 states
    result_df = pd.DataFrame({
        "state": top_states["ent"],
        "average_nna02": top_states["mean"],
        "num_households": top_states["count"]
    })

    return result_df