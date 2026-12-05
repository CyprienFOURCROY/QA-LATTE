import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where Liconsa Milk is "Yes" (1)
    liconsa_yes = df_in[df_in["in03a"] == 1]

    # Calculate average of "Amount received directly Other Government Program" for households where Liconsa Milk is "No" (3)
    avg_other_gov_no = df_in[df_in["in03a"] == 3]["in02a10"].mean()

    # Filter households where Liconsa Milk is "Yes" and amount > average of "No" group
    filtered_households = liconsa_yes[liconsa_yes["in02a10"] > avg_other_gov_no]

    # Sort by "Amount received directly Other Government Program" descending and take top 5
    top_5 = filtered_households.nlargest(5, "in02a10")[["folio", "in02a10"]]

    return top_5