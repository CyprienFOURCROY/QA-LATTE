import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    avg_paid = df_crh.loc[df_crh["crh03_1"] == 1, "crh03_2"].mean()
    df = df_portad.merge(df_crh, on="folio", how="inner")
    mask = (df["crh01_1b"] == 2) & (df["edad"] > 35) & (df["crh03_2"] < avg_paid)
    result = df.loc[mask, ["folio", "edad", "ent", "crh03_2"]].rename(
        columns={
            "folio": "Household ID",
            "edad": "Age Interviewed",
            "ent": "State",
            "crh03_2": "Value money paid in pesos last 12 months"
        }
    )
    return result