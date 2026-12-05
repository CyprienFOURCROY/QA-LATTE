import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1]

    # Merge the filtered households with the portad table
    df_merged = pd.merge(df_ah_filtered, df_portad, on=["folio"])

    # Calculate the total "Value living house" (missing values count as 0)
    df_merged["total_value_living_house"] = df_merged["ah04a_2"].fillna(0)

    # Group by "State" and calculate the average of the total "Value living house"
    df_grouped = df_merged.groupby("ent")["total_value_living_house"].mean().reset_index()

    # Sort the groups by the average in descending order and select the top 5
    df_sorted = df_grouped.sort_values("total_value_living_house", ascending=False).head(5)

    return df_sorted