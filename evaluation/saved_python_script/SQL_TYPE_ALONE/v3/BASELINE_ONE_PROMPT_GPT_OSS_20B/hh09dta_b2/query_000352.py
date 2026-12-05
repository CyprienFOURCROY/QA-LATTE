import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df = pd.merge(df_portad, df_inr, on=["folio", "ls"], how="inner")
    avg_age_no = df.loc[df["inr02a"] == 3, "edad"].mean()
    result = df.loc[(df["inr02a"] == 1) & (df["edad"] > avg_age_no)]
    return result