import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_filtered = df_portad[df_portad["edad"] > 0]
    result = df_filtered.groupby("ent", as_index=False)["edad"].mean()
    result = result.rename(columns={"edad": "average_age"})
    result = result.sort_values("average_age")
    return result