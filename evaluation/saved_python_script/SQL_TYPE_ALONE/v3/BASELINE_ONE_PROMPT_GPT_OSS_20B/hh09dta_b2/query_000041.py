import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Households with motor vehicle ownership
    hv_folios = df_ah.loc[df_ah["ah03d"] == 1, "folio"].unique()
    # Households with credit/loan value
    credit_folios = df_crh.loc[df_crh["crh02_1"] == 1, "folio"].unique()
    # Qualifying households
    qualifying_folios = np.intersect1d(hv_folios, credit_folios)

    # Average age per household
    df_hh = df_portad[df_portad["folio"].isin(qualifying_folios)]
    hh_avg_age = df_hh.groupby("folio")["edad"].mean().reset_index(name="avg_age")

    # State per household
    hh_state = df_portad[["folio", "ent"]].drop_duplicates()
    hh_avg_age = hh_avg_age.merge(hh_state, on="folio", how="left")

    # Average age per state
    state_avg = hh_avg_age.groupby("ent")["avg_age"].mean().reset_index(name="average_age")

    # Filter states with average age > 30
    state_avg = state_avg[state_avg["average_age"] > 30]

    return state_avg