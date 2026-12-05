import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households with Age Interviewed > 30
    filtered_df = df_portad[df_portad["edad"] > 30]

    # Filter households with Which type of institution HHM have savings: Bank
    filtered_df = filtered_df[df_crh["crh01_1b"] == 2]

    # Filter households with Last 12 months HHM produce/sell dairy food: Yes
    filtered_df = filtered_df[df_in["inr02a"] == 1]

    # Group by Household ID and get the maximum Age Interviewed
    max_age_df = filtered_df.groupby("folio")["edad"].max().reset_index()

    # Merge the maximum Age Interviewed with the original filtered DataFrame
    result_df = pd.merge(filtered_df, max_age_df, on="folio")

    # Sort the result by Age Interviewed in descending order
    result_df = result_df.sort_values(by="edad", ascending=False)

    # Return the top 10 households
    return result_df.head(10)