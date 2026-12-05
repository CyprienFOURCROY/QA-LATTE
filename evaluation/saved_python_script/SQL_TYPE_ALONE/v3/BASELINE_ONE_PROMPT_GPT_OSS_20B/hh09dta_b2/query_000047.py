import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh, on="folio", how="inner")
    df_oaxaca = df[df["ent"] == 20]
    avg_vlh18 = df_oaxaca["vlh18"].mean()
    result = df_oaxaca[df_oaxaca["vlh18"] > avg_vlh18][["folio", "ent", "edad", "vlh18", "vlh04"]]
    result = result.rename(columns={
        "folio": "Household ID",
        "ent": "State",
        "edad": "Age Interviewed",
        "vlh18": "Total times entered rob house/business/parcel",
        "vlh04": "Feel safe at home?"
    })
    return result