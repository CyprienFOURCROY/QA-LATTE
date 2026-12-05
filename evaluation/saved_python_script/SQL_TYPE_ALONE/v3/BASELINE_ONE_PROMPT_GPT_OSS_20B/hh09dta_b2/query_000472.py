import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df = pd.merge(df_in, df_vlh, on="folio", how="inner")
    avg = df["in02a10"].mean(skipna=True)
    mask = (
        (df["in02a10"] > avg) &
        (df["vlh04"] == 3) &
        df["vlh01a"].isna() &
        df["vlh01b"].isna() &
        df["vlh01c"].isna() &
        df["vlh01d"].isna()
    )
    result = df.loc[mask, ["folio", "in02a10", "vlh04"]].copy()
    result = result.rename(columns={
        "folio": "Household ID",
        "in02a10": "Amount received directly Other Government Program",
        "vlh04": "Feel safe at home?"
    })
    return result