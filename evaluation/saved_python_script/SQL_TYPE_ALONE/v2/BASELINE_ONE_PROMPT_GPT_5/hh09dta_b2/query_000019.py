import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"][["folio", "ent"]].copy()
    df_inr = tables["ii_inr"][["folio", "inr02d", "inr04d"]].copy()
    df_ah = tables["ii_ah"][["folio", "ah03m"]].copy()

    # Identify households meeting conditions
    inr_cond = (
        df_inr.assign(inr02d_yes=df_inr["inr02d"] == 1)
        .groupby("folio", as_index=False)["inr02d_yes"]
        .max()
    )
    ah_cond = (
        df_ah.assign(ah03m_yes=df_ah["ah03m"] == 1)
        .groupby("folio", as_index=False)["ah03m_yes"]
        .max()
    )
    eligible_households = inr_cond.merge(ah_cond, on="folio", how="inner")
    eligible_households = eligible_households[
        eligible_households["inr02d_yes"] & eligible_households["ah03m_yes"]
    ][["folio"]]

    # Household total of last month eggs sold (missing as 0)
    df_inr["inr04d"] = df_inr["inr04d"].fillna(0)
    egg_totals = (
        df_inr.groupby("folio", as_index=False)["inr04d"]
        .sum()
        .rename(columns={"inr04d": "egg_last_month_total"})
    )

    egg_totals = egg_totals.merge(eligible_households, on="folio", how="inner")

    # Map households to state
    state_by_folio = df_portad.groupby("folio", as_index=False)["ent"].first()

    eggs_with_state = egg_totals.merge(state_by_folio, on="folio", how="inner")

    # For each state, take the maximum household total
    max_by_state = (
        eggs_with_state.groupby("ent", as_index=False)["egg_last_month_total"]
        .max()
        .rename(columns={"egg_last_month_total": "max_egg_last_month_total"})
    )

    top5 = max_by_state.sort_values(
        by="max_egg_last_month_total", ascending=False
    ).head(5)

    top5 = top5.assign(ent=top5["ent"].astype("Int64"))

    return top5[["ent", "max_egg_last_month_total"]]