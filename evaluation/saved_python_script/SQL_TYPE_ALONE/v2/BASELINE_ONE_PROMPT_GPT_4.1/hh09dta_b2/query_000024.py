import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter for age >= 18
    df_portad_18 = df_portad[df_portad["edad"] >= 18]

    # Filter for poultry ownership == Yes (1)
    df_ah_poultry = df_ah[df_ah["ah03m"] == 1]

    # Merge on household ID ("folio") and individual ID ("ls")
    merged = pd.merge(
        df_portad_18,
        df_ah_poultry[["folio", "ls"]],
        on=["folio", "ls"],
        how="inner"
    )

    # Count households per state
    result = (
        merged.groupby("ent")
        .size()
        .reset_index(name="num_households")
        .sort_values("num_households", ascending=False)
        .reset_index(drop=True)
    )

    return result