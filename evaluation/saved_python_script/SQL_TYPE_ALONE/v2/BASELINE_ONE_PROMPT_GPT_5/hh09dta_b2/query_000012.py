import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"][["folio", "ah03f", "ah04f_2"]].copy()
    df_nna = tables["ii_nna"][["folio", "nna01"]].copy()
    df_portad = tables["ii_portad"][["folio", "ent"]].copy()

    df = df_ah.merge(df_nna, on="folio", how="inner").merge(df_portad, on="folio", how="inner")

    # Average over households: owns wash machine/stove = Yes, non-ag business = No, State = Oaxaca, non-missing value
    mask_avg = (
        (df["ah03f"] == 1) &
        (df["nna01"] == 2) &
        (df["ent"] == 20) &
        (df["ah04f_2"].notna())
    )
    avg_val = df.loc[mask_avg, "ah04f_2"].mean()

    # Final selection: owns wash machine/stove = Yes, non-ag business = Yes, State = Oaxaca, value > avg
    mask_final = (
        (df["ah03f"] == 1) &
        (df["nna01"] == 1) &
        (df["ent"] == 20) &
        (df["ah04f_2"].notna()) &
        (df["ah04f_2"] > avg_val)
    )

    res = df.loc[mask_final, ["folio", "ah04f_2"]].sort_values("ah04f_2", ascending=False).head(50)
    res = res.rename(columns={"folio": "Household ID", "ah04f_2": "Value wash machine/stove"}).reset_index(drop=True)

    return res