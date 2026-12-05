import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where Age Interviewed is greater than 50
    filtered_df = df_portad[df_portad["edad"] > 50]

    # Merge the filtered households with the income data
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Compute the total "Amount received directly Other Government Program"
    total_amount = merged_df["in02a10_1"].fillna(0).astype(int).sum()

    # Return the result as a one-row DataFrame
    return pd.DataFrame({"total_amount": [total_amount]})