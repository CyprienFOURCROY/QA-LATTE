import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent", "edad"]].drop_duplicates(subset=["folio"])
    df_crh = tables["ii_crh"][["folio", "crh02_1", "crh02_2"]].drop_duplicates(subset=["folio"])
    df_vlh = tables["ii_vlh"][["folio", "vlh04"]].drop_duplicates(subset=["folio"])

    base = df_portad.merge(df_crh, on="folio", how="inner")
    base = base.merge(df_vlh, on="folio", how="inner")

    mask_avg = (
        (base["ent"] == 20.0) &
        (base["edad"] >= 18.0) &
        (base["crh02_1"] == 1.0) &
        (base["crh02_2"] > 0)
    )
    avg_val = base.loc[mask_avg, "crh02_2"].mean()

    considered = base[
        (base["ent"] == 20.0) &
        (base["edad"] >= 18.0) &
        (base["crh02_2"] >= avg_val) &
        (base["vlh04"].isin([1.0, 2.0]))
    ]

    result = (
        considered.groupby("vlh04", dropna=False)
        .size()
        .reset_index(name="num_households")
        .sort_values("num_households", ascending=False)
        .reset_index(drop=True)
    )

    result["num_households"] = result["num_households"].astype(int)
    return result