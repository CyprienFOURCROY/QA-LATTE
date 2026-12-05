import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    # Compute average of crh03_2 where crh03_1 == 1 (Value)
    avg_paid = df_crh.loc[df_crh["crh03_1"] == 1, "crh03_2"].mean()
    # Filter households with crh02_1 == 1 (Value) and crh02_2 > avg_paid
    filtered = df_crh.loc[
        (df_crh["crh02_1"] == 1) & (df_crh["crh02_2"] > avg_paid),
        ["folio", "crh02_1", "crh02_2", "crh03_1", "crh03_2"]
    ]
    # Get top 5 by crh02_2 descending
    result = filtered.sort_values(by="crh02_2", ascending=False).head(5).reset_index(drop=True)
    return result