import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households with age > 30
    df_portad_age = df_portad[df_portad["edad"] > 30]

    # Filter households where dairy food production/sale is Yes (inr02a == 1)
    df_inr_yes = df_inr[df_inr["inr02a"] == 1]

    # Filter households where savings institution is Bank (crh01_1b == 2)
    df_crh_bank = df_crh[df_crh["crh01_1b"] == 2]

    # Merge the three tables on folio
    df_merge = df_portad_age.merge(df_inr_yes, on="folio", how="inner", suffixes=("", "_inr"))
    df_merge = df_merge.merge(df_crh_bank, on="folio", how="inner", suffixes=("", "_crh"))

    # Identify top 10 households by highest age
    top_folios = (
        df_merge[["folio", "edad"]]
        .drop_duplicates(subset="folio")
        .sort_values(by="edad", ascending=False)
        .head(10)["folio"]
        .tolist()
    )

    # Return all recorded information for those households
    result = df_merge[df_merge["folio"].isin(top_folios)]

    return result