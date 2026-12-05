import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    # Households with Liconsa Milk Yes (in03b == 1)
    df_yes = df_in[df_in["in03b"] == 1]
    # Households with Liconsa Milk No (in03b == 3)
    df_no = df_in[df_in["in03b"] == 3]
    # Compute average of Amount received directly Other Government Program (in02a10) for No group, ignoring NaNs
    avg_other_program = df_no["in02a10"].mean()
    # Filter Yes group where in02a10 > average
    df_filtered = df_yes[df_yes["in02a10"] > avg_other_program]
    # Sort descending by in02a10 and take top 5
    result = df_filtered.sort_values("in02a10", ascending=False).head(5)[["folio", "in02a10"]]
    return result.reset_index(drop=True)