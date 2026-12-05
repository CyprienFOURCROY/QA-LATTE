import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM owns living house (Yes)
    df_ah_yes = df_ah[df_ah["ah03a"] == 1]
    
    # Join with credit info on household ID
    df_ah_crh = df_ah_yes.merge(
        df_crh[["folio", "crh04_1", "crh04_2"]],
        on="folio",
        how="inner"
    )
    
    # Apply credit conditions
    df_filtered = df_ah_crh[
        (df_ah_crh["crh04_1"] == 1) & (df_ah_crh["crh04_2"] > 5000)
    ]
    
    # Join with demographic info on household and individual ID
    df_final = df_filtered.merge(
        df_portad[["folio", "ls", "edad", "ent"]],
        on=["folio", "ls"],
        how="inner"
    )
    
    # Compute average age per state
    result = (
        df_final.groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age", "ent": "State"})
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    return result