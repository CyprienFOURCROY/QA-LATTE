import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    # Merge on household ID
    df = df_portad.merge(df_nna, on="folio", how="inner")
    # Filter households with non-ag business owned/shares
    df_yes = df[df["nna01"] == 1]
    # Group by state and compute maximum age
    result = (
        df_yes.groupby("ent", as_index=False)["edad"]
        .max()
        .rename(columns={"edad": "max_age"})
    )
    return result