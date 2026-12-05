import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Step 1: Households with poultry, value poultry? == Yes, and value poultry not null
    mask_poultry_yes = (df_ah["ah03m"] == 1.0) & (df_ah["ah04m_1"] == 1.0) & (~df_ah["ah04m_2"].isna())

    # Step 2: For average, restrict to those who also received Liconsa Milk (in03a == 1)
    # Need to join on folio and ls
    df_ah_sub = df_ah.loc[mask_poultry_yes, ["folio", "ls", "ah04m_2"]]
    df_in_sub = df_in[["folio", "in03a"]].copy()
    # Merge on folio (ls is individual, but in03a is at household level)
    df_merge = pd.merge(df_ah_sub, df_in_sub, on="folio", how="left")
    mask_liconsa = df_merge["in03a"] == 1.0
    # Compute average value poultry for those with Liconsa Milk
    avg_value_poultry = df_merge.loc[mask_liconsa, "ah04m_2"].mean()

    # Step 3: Now, select all households with poultry, value poultry? == Yes, value poultry not null, and value poultry > avg
    mask_above_avg = mask_poultry_yes & (df_ah["ah04m_2"] > avg_value_poultry)
    df_above_avg = df_ah.loc[mask_above_avg, ["folio", "ls", "ah04m_2"]]

    # Step 4: Get State for each household (join with ii_portad on folio and ls)
    df_portad_sub = df_portad[["folio", "ls", "ent"]]
    df_final = pd.merge(df_above_avg, df_portad_sub, on=["folio", "ls"], how="left")

    # Step 5: Group by State, compute average value poultry and count, get top 10
    result = (
        df_final.groupby("ent")
        .agg(avg_value_poultry=("ah04m_2", "mean"), num_households=("ah04m_2", "count"))
        .sort_values("avg_value_poultry", ascending=False)
        .head(10)
        .reset_index()
        .rename(columns={"ent": "State"})
    )

    return result