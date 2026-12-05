import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    # Keep only rows where Value electronic device? is Yes and value is not null
    df_yes = df_ah[(df_ah["ah04e_1"] == 1) & (~df_ah["ah04e_2"].isna())]
    # Aggregate by household to get a single value per household
    df_household = df_yes.groupby("folio", as_index=False)["ah04e_2"].first()
    # Compute average value
    avg_value = df_household["ah04e_2"].mean()
    # Filter households with value greater than average
    result = df_household[df_household["ah04e_2"] > avg_value][["folio", "ah04e_2"]]
    return result