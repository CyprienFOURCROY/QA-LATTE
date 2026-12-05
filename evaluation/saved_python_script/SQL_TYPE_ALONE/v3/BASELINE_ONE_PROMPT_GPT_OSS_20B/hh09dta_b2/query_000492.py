import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    avg_age_oaxaca = df_portad.loc[df_portad["ent"] == 20, "edad"].mean()
    df_ah_yes = df_ah[df_ah["ah03d"] == 1]
    df_merged = df_ah_yes.merge(df_portad[["folio", "ls", "edad", "ent"]], on=["folio", "ls"], how="inner")
    df_filtered = df_merged[(df_merged["ent"] == 14) & (df_merged["edad"] > avg_age_oaxaca)]
    result = df_filtered[["folio", "edad", "ent"]].drop_duplicates(subset="folio")
    result = result.rename(columns={"folio": "Household ID", "edad": "Age Interviewed", "ent": "State"})
    return result