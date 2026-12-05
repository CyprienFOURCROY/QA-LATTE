import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Step 1: Filter for Oaxaca (ent==20), Age Interviewed >=18
    df_portad_filt = df_portad[(df_portad["ent"] == 20.0) & (df_portad["edad"] >= 18)]

    # Step 2: Merge with ii_nna on folio to get nna01 (HHM owns/shares non-ag business)
    df1 = pd.merge(df_portad_filt, df_nna[["folio", "nna01"]], on="folio", how="left")

    # Step 3: Merge with ii_vlh on folio to get vlh18a (Total times entered rob house/business/parcel since 2005)
    df1 = pd.merge(df1, df_vlh[["folio", "vlh18a"]], on="folio", how="left")

    # Step 4: Compute average vlh18a for those with nna01==1 ("Yes"), ignoring missing values
    mask_yes = df1["nna01"] == 1.0
    avg_vlh18a = df1.loc[mask_yes, "vlh18a"].dropna().mean()

    # Step 5: Select households with nna01==2 ("No") and vlh18a >= avg_vlh18a
    mask_no = df1["nna01"] == 2.0
    mask_vlh18a = df1["vlh18a"].notna() & (df1["vlh18a"] >= avg_vlh18a)
    df_final = df1[mask_no & mask_vlh18a]

    # Step 6: Sort by vlh18a descending, take top 50
    df_final = df_final.sort_values("vlh18a", ascending=False).head(50)

    # Step 7: Prepare output
    out = df_final[["folio", "vlh18a", "nna01"]].copy()
    out = out.rename(columns={
        "folio": "Household ID",
        "vlh18a": "Total times entered rob house/business/parcel since 2005",
        "nna01": "HHM owns/shares non-ag business"
    })
    # Map nna01 to string values
    out["HHM owns/shares non-ag business"] = out["HHM owns/shares non-ag business"].map({1.0: "Yes", 2.0: "No"})

    return out.reset_index(drop=True)