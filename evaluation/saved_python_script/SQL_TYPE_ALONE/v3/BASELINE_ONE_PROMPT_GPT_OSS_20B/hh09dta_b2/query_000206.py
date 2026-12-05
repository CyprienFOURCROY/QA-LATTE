import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Households with motor car
    motor_folios = df_ah.loc[df_ah["ah03d1"] == 1, "folio"].unique()
    hh_avg_age = df_portad.groupby("folio")["edad"].mean().reset_index(name="avg_age")
    motor_hh = hh_avg_age[hh_avg_age["folio"].isin(motor_folios)]

    # States with at least one household that received Pronjag
    pronjag_folios = df_in.loc[df_in["in03b"] == 1, "folio"].unique()
    pronjag_states = (
        df_in[df_in["folio"].isin(pronjag_folios)]
        .merge(df_portad[["folio", "ent"]], on="folio", how="left")
        .loc[:, "ent"]
        .unique()
    )

    # Filter motor households to those states
    motor_hh = motor_hh.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    motor_hh = motor_hh[motor_hh["ent"].isin(pronjag_states)]

    # Compute average age per state
    state_avg_age = (
        motor_hh.groupby("ent")["avg_age"]
        .mean()
        .reset_index(name="average_age")
    )

    # Top 3 states by average age
    result = state_avg_age.sort_values("average_age", ascending=False).head(3)
    return result.rename(columns={"ent": "State"})