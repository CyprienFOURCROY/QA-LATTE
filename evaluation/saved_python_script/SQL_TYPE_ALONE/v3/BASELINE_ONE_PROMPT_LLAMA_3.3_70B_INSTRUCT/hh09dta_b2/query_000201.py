import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    df_nna = df_nna[df_nna["nna01"] == 1]
    df_nna = df_nna[["folio"]]

    df_su = df_su[df_su["su03"] > 0.5]
    df_su = df_su[["folio", "su03"]]

    df_result = pd.merge(df_nna, df_su, on="folio")
    df_result = df_result.sort_values(by="su03", ascending=False)

    return df_result[["su03"]]