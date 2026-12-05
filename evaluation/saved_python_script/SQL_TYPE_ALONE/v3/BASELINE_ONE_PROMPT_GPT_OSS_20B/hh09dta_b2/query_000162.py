import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    avg_value = df_ah.loc[(df_ah["ah03d1"] == 1) & (df_ah["ah04a_2"] > 0), "ah04a_2"].mean()
    result = df_ah.loc[
        (df_ah["ah03d1"] == 3) &
        (df_ah["ah04a_2"] > 0) &
        (df_ah["ah04a_2"] > avg_value),
        ["folio", "ah03d1", "ah04a_2"]
    ].rename(columns={
        "folio": "Household ID",
        "ah03d1": "HHM owns motor car?",
        "ah04a_2": "Value living house"
    })
    return result.reset_index(drop=True)