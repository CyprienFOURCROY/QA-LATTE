import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    df_ah = df_ah[df_ah["ah03c"] == 1.0]
    df_ah = df_ah[["folio", "ls"]]
    df_portad = df_portad[["folio", "ls", "edad"]]
    df_portad = df_portad.rename(columns={"ls": "ls_portad"})

    df = pd.merge(df_ah, df_portad, on="folio")
    df = df[df["ls"] == df["ls_portad"]]
    df = df[["folio", "edad"]]
    df = df.sort_values(by="edad", ascending=False)

    return df