import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent", "edad"]]
    df_inr = tables["ii_inr"][["folio", "inr02j"]]
    df_vlh = tables["ii_vlh"][["folio", "vlh07a", "vlh02_1"]]

    df = df_inr.merge(df_vlh, on="folio", how="inner").merge(df_portad, on="folio", how="inner")

    mask = (
        (df["inr02j"] == 3.0) &
        (df["vlh07a"] == 3.0) &
        (df["vlh02_1"] == 1.0) &
        (df["edad"] >= 30.0)
    )
    df_filt = df.loc[mask]

    if df_filt.empty:
        return pd.DataFrame({"ent": pd.Series(dtype=df["ent"].dtype), "num_households": pd.Series(dtype="int64")})

    counts = df_filt.groupby("ent", as_index=False).size().rename(columns={"size": "num_households"})
    avg_count = counts["num_households"].mean()

    eligible = counts[counts["num_households"] > avg_count]
    result = eligible.sort_values(by=["num_households", "ent"], ascending=[False, True]).head(5).reset_index(drop=True)

    return result