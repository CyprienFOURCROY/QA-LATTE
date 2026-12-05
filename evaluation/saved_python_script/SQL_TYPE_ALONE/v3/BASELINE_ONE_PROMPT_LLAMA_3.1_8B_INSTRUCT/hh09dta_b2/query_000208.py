import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Filter households whose "Age Interviewed" is greater than 30 and for which the answer to "HHM owns motor car?" is "Yes" and whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_portad.merge(df_in, on="folio")
    filtered_df = filtered_df.merge(df_ah, on="folio")
    filtered_df = filtered_df.merge(df_inr, on="folio")
    filtered_df = filtered_df[(filtered_df["edad"] > 30) & (filtered_df["ah03d1"] == 1) & (filtered_df["in02a10"] > 0)]

    # Group by "State" and calculate the average "Value living house" (ignoring missing values)
    avg_value_living_house = filtered_df.groupby("ent")["ah04a_2"].mean().reset_index()

    # Get the top 3 values of "State" with the highest average "Value living house"
    top_3_states = avg_value_living_house.nlargest(3, "ah04a_2")

    return top_3_states