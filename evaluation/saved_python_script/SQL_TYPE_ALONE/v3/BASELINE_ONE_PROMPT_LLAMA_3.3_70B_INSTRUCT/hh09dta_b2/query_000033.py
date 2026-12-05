import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households that own a living house
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1]

    # Filter households with total debts + interests as "Value" and value greater than 5000
    df_crh_filtered = df_crh[(df_crh["crh04_1"] == 1) & (df_crh["crh04_2"] > 5000)]

    # Merge the filtered dataframes on "folio"
    df_merged = pd.merge(df_ah_filtered, df_crh_filtered, on="folio")

    # Merge the merged dataframe with "ii_portad" on "folio"
    df_merged = pd.merge(df_merged, df_portad, on="folio")

    # Group by "ent" (State) and calculate the average "edad" (Age Interviewed)
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()

    # Sort the dataframe by the average "edad" in descending order and get the top 5
    df_sorted = df_grouped.sort_values(by="edad", ascending=False).head(5)

    return df_sorted