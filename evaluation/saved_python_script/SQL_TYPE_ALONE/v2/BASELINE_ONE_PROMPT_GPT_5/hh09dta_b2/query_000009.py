import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent"]].drop_duplicates(subset="folio")
    df_inr = tables["ii_inr"][["folio", "inr04f"]].copy()

    df_inr["inr04f"] = df_inr["inr04f"].fillna(0)
    hh_totals = df_inr.groupby("folio", as_index=False)["inr04f"].sum()

    positive_mask = hh_totals["inr04f"] > 0
    avg_positive = hh_totals.loc[positive_mask, "inr04f"].mean()

    hh_totals_ent = hh_totals.merge(df_portad, on="folio", how="inner")

    state_max = hh_totals_ent.groupby("ent", as_index=False)["inr04f"].max()

    if np.isnan(avg_positive):
        result = state_max.iloc[0:0].copy()
    else:
        result = state_max[state_max["inr04f"] > avg_positive].copy()

    result = result.sort_values(by="inr04f", ascending=False).reset_index(drop=True)
    result = result.rename(columns={"inr04f": "max_total_last_month_crafts"})
    return result[["ent", "max_total_last_month_crafts"]]