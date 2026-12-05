import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Filter for head of household (ls == 1) who owns a motor vehicle (ah03d == 1)
    df_ah_head = df_ah[(df_ah["ls"] == 1) & (df_ah["ah03d"] == 1)]

    # Filter households with chemical fertilizer expense > 0
    df_su_exp = df_su[df_su["su231"] > 0]

    # Merge head-of-household info with expense info on folio
    df_merged = df_ah_head.merge(df_su_exp[["folio"]], on="folio", how="inner")

    # Keep only head-of-household records in portad to get age and state
    df_portad_head = df_portad[df_portad["ls"] == 1]

    # Merge with portad to get edad and ent
    df_final = df_merged.merge(df_portad_head[["folio", "ent", "edad"]], on="folio", how="inner")

    # Compute average age and household count per state
    result = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "nunique"))
        .reset_index()
        .sort_values("average_age", ascending=False)
        .head(5)
        .rename(columns={"ent": "State"})
    )

    return result