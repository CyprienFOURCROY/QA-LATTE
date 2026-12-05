import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Age Interviewed" is greater than 40 and for which the answer to "Feel safe at home?" is "Unsafe"
    filtered_df = df_portad[(df_portad["edad"] > 40) & (df_portad["vlh01e"] == 3)]

    # Merge the filtered households with the "ii_in" table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Filter households for which the "Amount received directly Other Government Program" is greater than 0
    filtered_df = merged_df[merged_df["in02a10"] > 0]

    # Calculate the average of the "Amount received directly Other Government Program" across these households
    avg_amount = filtered_df["in02a10"].mean()

    # Return the average as a one-row DataFrame
    return pd.DataFrame({"average_amount": [avg_amount]})