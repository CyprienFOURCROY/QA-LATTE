import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_no_house = df_ah[df_ah["ah03a"] == 3]
    df_join = df_no_house.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    df_group = df_join.groupby("ent", as_index=False)["ah04e_2"].mean()
    df_group = df_group.rename(columns={"ah04e_2": "average_value_electronic_device"})
    df_filtered = df_group[df_group["average_value_electronic_device"] > 500]
    df_sorted = df_filtered.sort_values("average_value_electronic_device", ascending=False)
    return df_sorted