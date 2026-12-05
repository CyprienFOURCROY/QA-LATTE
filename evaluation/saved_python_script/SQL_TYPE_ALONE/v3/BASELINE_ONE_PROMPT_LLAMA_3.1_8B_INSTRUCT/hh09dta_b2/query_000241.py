import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1]

    # Merge the filtered households with the households table
    df_portad_filtered = pd.merge(df_portad, df_ah_filtered, on="folio")

    # Merge the filtered households with the income table
    df_in_filtered = pd.merge(df_in, df_portad_filtered, on="folio")

    # Filter households for which the average "Value living house" is greater than 150000
    df_in_filtered = df_in_filtered.groupby("ent").filter(lambda x: np.mean(x["ah04a_2"].dropna()) > 150000)

    # Group the filtered households by "State" and calculate the average "Amount received directly Other Government Program"
    df_grouped = df_in_filtered.groupby("ent")[["in02a10_1", "in02a10_2"]].mean().reset_index()

    # Filter out missing values
    df_grouped = df_grouped.dropna(subset=["in02a10_1", "in02a10_2"])

    # Group the filtered households by "State" and calculate the average "Amount received directly Other Government Program"
    df_grouped = df_grouped.groupby("ent")[["in02a10_1", "in02a10_2"]].mean().reset_index()

    # Sort the grouped households by the average "Amount received directly Other Government Program" in descending order
    df_grouped = df_grouped.sort_values(by="in02a10_2", ascending=False)

    # Select the top 5 households
    df_grouped = df_grouped.head(5)

    # Calculate the average "Value living house" for each household
    df_grouped["avg_value_living_house"] = df_grouped.apply(lambda row: np.mean(df_in_filtered[df_in_filtered["ent"] == row["ent"]]["ah04a_2"].dropna()), axis=1)

    # Return the result
    return df_grouped