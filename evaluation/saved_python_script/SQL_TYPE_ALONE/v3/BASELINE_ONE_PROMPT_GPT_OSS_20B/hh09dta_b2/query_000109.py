import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM owns living house (ah03a == 1)
    df_ah_yes = df_ah[df_ah["ah03a"] == 1]
    # Merge with portad on folio to get state and age
    df_merged = df_ah_yes.merge(df_portad, on="folio", how="inner")
    # Group by state (ent) and compute average age
    result = (
        df_merged.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
    )
    return result