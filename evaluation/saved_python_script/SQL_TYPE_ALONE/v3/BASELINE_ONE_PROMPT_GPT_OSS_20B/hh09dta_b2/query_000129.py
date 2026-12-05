import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM owns electronic device (Yes = 1)
    df_filtered = df_ah[df_ah["ah03e"] == 1]
    # Merge with portad to get age and state
    df_merged = pd.merge(df_filtered, df_portad, on=["folio", "ls"], how="inner")
    # Group by state (ent) and compute average age
    result = (
        df_merged.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
    )
    return result