import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households that produce/sell dairy food
    dairy_households = df_inr[df_inr["inr02a"] == 1]

    # Merge with portad to get age information
    merged_df = pd.merge(dairy_households, df_portad, on=["folio", "ls"])

    # Merge with ah to get value of living house
    merged_df = pd.merge(merged_df, df_ah, on=["folio", "ls"])

    # Filter out rows where value of living house is not available or less than 500000
    merged_df = merged_df[(merged_df["ah04a_1"] == 1) & (~merged_df["ah04a_2"].isna())]
    merged_df = merged_df[merged_df["ah04a_2"] > 500000]

    # Group by state and calculate required statistics
    result = (
        merged_df
        .groupby("ent")
        .agg(
            {
                "edad": ["mean", "count"],
                "ah04a_2": "max",
            }
        )
        .reset_index()
    )

    # Rename columns for clarity
    result.columns = ["state", "average_age", "household_count", "max_value_living_house"]

    # Filter states with at least 10 households
    result = result[result["household_count"] >= 10]

    # Sort by average age in descending order
    result = result.sort_values(by="average_age", ascending=False)

    # Filter for states with average age greater than 35
    result = result[result["average_age"] > 35]

    # Select top 5 states
    result = result.head(5)

    return result