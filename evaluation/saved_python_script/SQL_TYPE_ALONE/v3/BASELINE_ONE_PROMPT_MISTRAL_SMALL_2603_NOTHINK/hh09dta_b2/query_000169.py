import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_nna, on="folio", how="inner")

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1) and age >= 18
    filtered = merged[(merged["nna01"] == 1.0) & (merged["edad"] >= 18)]

    # Group by 'ent' (State) and calculate average age
    result = filtered.groupby("ent")["edad"].mean().reset_index()

    # Rename columns for clarity
    result.columns = ["State", "Average_Age"]

    return result