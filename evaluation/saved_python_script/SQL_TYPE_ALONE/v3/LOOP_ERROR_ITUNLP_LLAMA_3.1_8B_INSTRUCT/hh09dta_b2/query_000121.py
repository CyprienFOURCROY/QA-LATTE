import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and 
    # whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_ah["folio"].isin(df_crh["folio"])) & (df_crh["crh02_1"] == 1)]

    # Merge the filtered households with the "Last 12 months money value in pesos owed credit/loans" column
    merged_df = pd.merge(filtered_df, df_crh[["folio", "crh02_2"]], on="folio")

    # Replace missing values with NaN
    merged_df["crh02_2"] = pd.to_numeric(merged_df["crh02_2"], errors="coerce")

    # Group by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans"
    grouped_df = merged_df.groupby("ent")["crh02_2"].mean().reset_index()

    # Filter the groups for which the average "Last 12 months money value in pesos owed credit/loans" is greater than 5000
    filtered_groups = grouped_df[grouped_df["crh02_2"] > 5000]

    # Sort the filtered groups by the average "Last 12 months money value in pesos owed credit/loans" in descending order
    sorted_groups = filtered_groups.sort_values("crh02_2", ascending=False)

    # Select the top 5 groups
    top_5_groups = sorted_groups.nlargest(5, "crh02_2")

    # Group by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans"
    avg_values = top_5_groups.groupby("ent")["crh02_2"].mean().reset_index()

    # Merge the top 5 groups with their average values
    result_df = pd.merge(top_5_groups, avg_values, on="ent")

    # Rename the columns
    result_df = result_df.rename(columns={"crh02_2_x": "average_value", "crh02_2_y": "avg_average_value"})

    # Return the top 5 groups with their average values
    return result_df