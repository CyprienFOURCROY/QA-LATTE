import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_filtered = df_in[df_in["inr02a"] == 1]

    # Group by "State" and calculate the average of "Last 12 months quantity sold: dairy products"
    # Missing values count as 0
    df_result = df_filtered.groupby("inr03a")["inr03a"].transform(lambda x: np.mean(x.fillna(0)))

    # Select only the unique "State" values
    df_result = df_result.reset_index()[["inr03a"]].drop_duplicates()

    return df_result