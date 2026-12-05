import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Step 1: Filter Oaxaca, age >= 18
    df_portad_filt = df_portad[(df_portad["ent"] == 20.0) & (df_portad["edad"] >= 18)]

    # Step 2: Merge with crh for credit/loans info
    df1 = pd.merge(df_portad_filt, df_crh, on="folio", how="inner")

    # Step 3: Compute average "crh02_2" for Oaxaca, age>=18, crh02_1==1, crh02_2>0
    mask_avg = (
        (df1["crh02_1"] == 1.0) &
        (df1["crh02_2"].notna()) &
        (df1["crh02_2"] > 0)
    )
    avg_crh02_2 = df1.loc[mask_avg, "crh02_2"].mean()

    # Step 4: Filter for crh02_2 >= avg, crh02_2 notna
    mask_main = (
        (df1["crh02_2"].notna()) &
        (df1["crh02_2"] >= avg_crh02_2)
    )
    df2 = df1.loc[mask_main, ["folio", "edad", "ent", "crh02_2"]]

    # Step 5: Merge with vlh for "vlh04" (Feel safe at home?)
    df3 = pd.merge(df2, df_vlh[["folio", "vlh04"]], on="folio", how="inner")

    # Step 6: Keep only "Very safe" (1) or "Safe" (2)
    df4 = df3[df3["vlh04"].isin([1.0, 2.0])]

    # Step 7: Count by "vlh04", sort descending
    counts = df4["vlh04"].value_counts().sort_values(ascending=False)

    # Map codes to labels
    code_to_label = {1.0: "Very safe", 2.0: "Safe"}
    result = pd.DataFrame({
        "Feel safe at home?": [code_to_label.get(k, k) for k in counts.index],
        "num_households": counts.values
    })

    return result