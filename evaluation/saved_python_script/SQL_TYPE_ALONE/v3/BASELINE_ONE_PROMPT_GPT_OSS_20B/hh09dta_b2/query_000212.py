import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    merged = pd.merge(df_in, df_nna, on="folio", how="inner")
    avg = merged.loc[merged["nna01"] == 1, "in02a2"].mean()
    result = merged.loc[(merged["in02a2"] > 0) & (merged["in02a2"] > avg), ["folio", "in02a2"]]
    return result.reset_index(drop=True)