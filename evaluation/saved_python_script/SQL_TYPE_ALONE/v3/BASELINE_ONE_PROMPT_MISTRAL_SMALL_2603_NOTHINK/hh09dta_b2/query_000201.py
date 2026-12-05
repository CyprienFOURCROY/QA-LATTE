import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    merged = pd.merge(df_nna, df_su, on="folio", how="inner")
    filtered = merged[(merged["nna01"] == 1.0) & (merged["su03"] > 0.5)]
    result = filtered[["folio", "su03"]].sort_values(by="su03", ascending=False).reset_index(drop=True)

    return result