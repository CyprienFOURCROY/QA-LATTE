import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    df_portad = tables["ii_portad"]

    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    df_su_yes = df_su[df_su["su01"] == 1]

    df_merged = df_nna_yes.merge(df_su_yes, on="folio", how="inner")
    df_merged = df_merged.merge(df_portad[["folio", "ent"]], on="folio", how="inner")

    overall_avg = df_merged["su03"].mean()

    state_stats = (
        df_merged.groupby("ent")
        .agg(average_plots=("su03", "mean"), household_count=("folio", "nunique"))
        .reset_index()
    )

    state_stats = state_stats[state_stats["average_plots"] > overall_avg]
    state_stats = state_stats.sort_values("average_plots", ascending=False).head(5)
    state_stats = state_stats.rename(columns={"ent": "State"})

    return state_stats[["State", "average_plots", "household_count"]]