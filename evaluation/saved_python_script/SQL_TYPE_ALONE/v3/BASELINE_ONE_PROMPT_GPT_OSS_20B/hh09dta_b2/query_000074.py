import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    filtered = df_portad[df_portad["edad"] > 0]
    grouped = filtered.groupby("ent")["edad"].max().reset_index()
    top5 = grouped.sort_values("edad", ascending=False).head(5)
    return top5.rename(columns={"edad": "max_age"})