import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    merged = pd.merge(df_ah, df_inr, on=["folio", "ls"], how="inner")
    filtered = merged[
        (merged["ah03a"] == 1) &
        (merged["inr02a"] == 1) &
        (merged["ah04a_1"] == 1) &
        (~merged["ah04a_2"].isna())
    ]
    if filtered.empty:
        return pd.DataFrame(columns=["folio", "ah03a", "ah04a_2"])
    avg_value = filtered["ah04a_2"].mean()
    result = filtered[filtered["ah04a_2"] >= avg_value][["folio", "ah03a", "ah04a_2"]].drop_duplicates(subset="folio")
    return result