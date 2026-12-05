import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent", "edad"]]
    df_nna = tables["ii_nna"][["folio", "nna01"]]
    df_vlh = tables["ii_vlh"][["folio", "vlh18a"]]

    df = df_portad.merge(df_nna, on="folio", how="inner").merge(df_vlh, on="folio", how="inner")

    df_base = df[(df["ent"] == 20.0) & (df["edad"] >= 18)].copy()

    mean_val = df_base.loc[df_base["nna01"] == 1.0, "vlh18a"].mean(skipna=True)

    df_no = df_base[(df_base["nna01"] == 2.0) & (df_base["vlh18a"].notna())].copy()
    df_sel = df_no[df_no["vlh18a"] >= mean_val].copy()

    df_sel = df_sel.sort_values(by=["vlh18a", "folio"], ascending=[False, True]).head(50)

    nna_map = {1.0: "Yes", 2.0: "No"}
    df_sel["HHM owns/shares non-ag business"] = df_sel["nna01"].map(nna_map)

    result = df_sel[["folio", "vlh18a", "HHM owns/shares non-ag business"]].rename(
        columns={
            "folio": "Household ID",
            "vlh18a": "Total times entered rob house/business/parcel since 2005",
        }
    ).reset_index(drop=True)

    return result