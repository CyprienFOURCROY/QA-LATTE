import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent"]].drop_duplicates(subset=["folio"])
    df_ah = tables["ii_ah"][["folio", "ah03g", "ah04g_1", "ah04g_2"]]
    df_nna = tables["ii_nna"][["folio", "nna01"]]

    cond_owns_domestic = df_ah["ah03g"] == 1.0
    cond_value_reported = df_ah["ah04g_1"] == 1.0
    cond_value_positive = df_ah["ah04g_2"] > 0

    df_ah_f = df_ah[cond_owns_domestic & cond_value_reported & cond_value_positive][["folio", "ah04g_2"]]
    df_nna_f = df_nna[df_nna["nna01"] == 1.0][["folio"]]

    df_filtered = (
        df_ah_f.merge(df_nna_f, on="folio", how="inner")
               .merge(df_portad, on="folio", how="inner")
    )

    if df_filtered.empty:
        return pd.DataFrame({"ent": pd.Series(dtype="float64"), "avg_value_domestic_appliance": pd.Series(dtype="float64")})

    state_avg = (
        df_filtered.groupby("ent", as_index=False)["ah04g_2"]
        .mean()
        .rename(columns={"ah04g_2": "avg_value_domestic_appliance"})
    )

    overall_mean_of_means = state_avg["avg_value_domestic_appliance"].mean()

    result = (
        state_avg[state_avg["avg_value_domestic_appliance"] > overall_mean_of_means]
        .sort_values("avg_value_domestic_appliance", ascending=False)
        .reset_index(drop=True)
    )

    return result