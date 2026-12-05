import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Households that produced/sold fattening animals in last 12 months
    hh_animals = df_inr.loc[df_inr["inr02j"] == 1.0, ["folio"]].drop_duplicates()

    # Map households to state
    folio_ent = df_portad[["folio", "ent"]].dropna(subset=["folio"]).drop_duplicates(subset=["folio"])
    hh_with_state = hh_animals.merge(folio_ent, on="folio", how="left").dropna(subset=["ent"])

    # Count households per state
    counts = (
        hh_with_state.groupby("ent")["folio"]
        .nunique()
        .rename("num_households")
        .reset_index()
    )

    if counts.empty:
        return counts

    avg_count = counts["num_households"].mean()

    result = (
        counts[(counts["num_households"] >= 5) & (counts["num_households"] > avg_count)]
        .sort_values(by=["num_households", "ent"], ascending=[False, True])
        .reset_index(drop=True)
    )

    return result