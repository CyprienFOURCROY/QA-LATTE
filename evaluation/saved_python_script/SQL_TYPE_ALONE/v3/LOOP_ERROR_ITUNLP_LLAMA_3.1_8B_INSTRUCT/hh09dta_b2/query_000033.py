import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Merge the ii_ah and ii_crh tables on the "folio" column
    merged_df = pd.merge(df_ah, df_crh, on="folio")

    # Filter households for which the answer to "HHM owns living house?" is "Yes" 
    # and whose "Total debts + interests" is "Value" and whose "Value pesos total debts + interests" is greater than 5000
    filtered_df = merged_df[(merged_df["ah03a"] == 1) & (merged_df["crh04_1"] == 1) & (merged_df["crh04_2"] > 5000)]

    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged DataFrame by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by="edad", ascending=False)

    # Select the top 5 rows
    top_5_df = sorted_df.head(5)

    return top_5_df