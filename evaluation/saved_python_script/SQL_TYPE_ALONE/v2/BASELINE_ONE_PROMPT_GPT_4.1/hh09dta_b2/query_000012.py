import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    # Step 1: Filter for Oaxaca (ent==20) and merge all relevant tables
    # Merge ah and portad on folio and ls
    df_ah_portad = pd.merge(
        df_ah,
        df_portad[["folio", "ls", "ent"]],
        on=["folio", "ls"],
        how="left"
    )

    # Merge with nna on folio
    df_all = pd.merge(
        df_ah_portad,
        df_nna[["folio", "nna01"]],
        on="folio",
        how="left"
    )

    # Step 2: Compute average "Value wash machine/stove" for:
    # - HHM owns wash machine/stove? == Yes (ah03f==1)
    # - HHM owns/shares non-ag business == No (nna01==2)
    # - State == Oaxaca (ent==20)
    # - ah04f_2 not null
    mask_avg = (
        (df_all["ah03f"] == 1.0) &
        (df_all["nna01"] == 2.0) &
        (df_all["ent"] == 20.0) &
        (df_all["ah04f_2"].notnull())
    )
    avg_value = df_all.loc[mask_avg, "ah04f_2"].mean()

    # Step 3: Select households for output:
    # - HHM owns wash machine/stove? == Yes (ah03f==1)
    # - HHM owns/shares non-ag business == Yes (nna01==1)
    # - Value wash machine/stove > avg_value
    # - State == Oaxaca (ent==20)
    # - ah04f_2 not null
    mask_out = (
        (df_all["ah03f"] == 1.0) &
        (df_all["nna01"] == 1.0) &
        (df_all["ent"] == 20.0) &
        (df_all["ah04f_2"].notnull()) &
        (df_all["ah04f_2"] > avg_value)
    )
    df_result = df_all.loc[mask_out, ["folio", "ah04f_2"]].copy()
    df_result = df_result.sort_values("ah04f_2", ascending=False).drop_duplicates("folio")
    df_result = df_result.head(50).reset_index(drop=True)
    df_result = df_result.rename(columns={"folio": "Household ID", "ah04f_2": "Value wash machine/stove"})
    return df_result