import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")
    mask_value = merged["crh02_1"] == 1
    avg = merged.loc[mask_value, "crh02_2"].mean()
    result = merged[
        (merged["ent"] == 20) &
        (merged["crh02_1"] == 1) &
        (merged["crh02_2"] > avg)
    ][["folio", "edad", "crh02_2"]]
    result = result.rename(
        columns={
            "folio": "Household ID",
            "edad": "Age Interviewed",
            "crh02_2": "Last 12 months money value in pesos owed credit/loans",
        }
    )
    return result.reset_index(drop=True)