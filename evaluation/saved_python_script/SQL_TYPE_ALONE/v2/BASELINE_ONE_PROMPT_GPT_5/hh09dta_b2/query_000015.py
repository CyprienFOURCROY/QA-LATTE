import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent", "edad"]].copy()
    df_nna = tables["ii_nna"][["folio", "nna01"]].copy()
    df_crh = tables["ii_crh"][["folio", "crh02_1"]].copy()
    df_vlh = tables["ii_vlh"][["folio", "vlh04"]].copy()

    # Filter Oaxaca
    oax_mask = df_portad["ent"] == 20
    avg_age_oax = df_portad.loc[oax_mask, "edad"].mean()

    df_portad_f = df_portad.loc[oax_mask & (df_portad["edad"] > avg_age_oax), ["folio"]]

    # Filters on other tables
    df_nna_f = df_nna.loc[df_nna["nna01"] == 1, ["folio"]]

    df_crh_f = df_crh.loc[df_crh["crh02_1"].isin([1.0, 2.0]), ["folio", "crh02_1"]]

    df_vlh_f = df_vlh.loc[df_vlh["vlh04"].isin([1.0, 2.0]), ["folio"]]

    # Merge all filters
    merged = (
        df_portad_f.merge(df_nna_f, on="folio", how="inner")
        .merge(df_crh_f, on="folio", how="inner")
        .merge(df_vlh_f, on="folio", how="inner")
    )

    # Group and count households by crh02_1
    result = (
        merged.groupby("crh02_1", as_index=False)
        .agg(num_households=("folio", "nunique"))
        .sort_values("num_households", ascending=False)
    )

    # Map codes to labels
    labels = {
        1.0: "Value",
        2.0: "Did not incur debts in the last 12 months",
    }
    result["last_12m_money_owed_credit_loans"] = result["crh02_1"].map(labels)

    # Final columns and order
    result = result[["last_12m_money_owed_credit_loans", "num_households"]]

    return result