import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Jalisco" and whose "Which type of institution HHM have savings: Do not have savings" is "Do not have savings" and whose "How much money has the household paid in the last 12 months" is "Do not have debts"
    filtered_df = df_portad.merge(df_crh, on="folio")
    filtered_df = filtered_df.merge(df_ah, on="folio")
    filtered_df = filtered_df[(filtered_df["ent"] == 14) & (filtered_df["crh01_1a"] == 1) & (filtered_df["crh03_1"] == 3)]

    # Group by the filtered households and count the number of households with a recorded "HHM owns motor car?" per household
    grouped_df = filtered_df.groupby(["ent", "crh01_1a", "crh03_1", "ah03d1"]).size().reset_index(name="count")

    # Group by the number of households with a recorded "HHM owns motor car?" per household and count the number of these households
    result_df = grouped_df.groupby("count").size().reset_index(name="number_of_households")

    # Sort the result in descending order
    result_df = result_df.sort_values(by="number_of_households", ascending=False)

    return result_df