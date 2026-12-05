import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    df_merged = pd.merge(df_nna_yes, df_portad, on="folio", how="inner")
    df_group = df_merged.groupby("ent", as_index=False)["edad"].mean()
    df_group = df_group.rename(columns={"edad": "average_age"})
    df_top5 = df_group.sort_values("average_age", ascending=False).head(5)
    return df_top5