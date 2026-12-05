import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    # Filter households where HHM owns electronic device (Yes = 1)
    owned = df_ah[df_ah["ah03e"] == 1]
    # Compute average value of electronic device, ignoring missing values
    avg_value = owned["ah04e_2"].mean()
    # Select households with value greater than average and non-missing
    filtered = owned[(owned["ah04e_2"] > avg_value) & (owned["ah04e_2"].notna())]
    # Get top 10 households by value
    top10 = filtered.sort_values("ah04e_2", ascending=False).head(10)
    # Return DataFrame with household ID and value
    result = top10[["folio", "ah04e_2"]].rename(columns={"ah04e_2": "Value electronic device"})
    return result.reset_index(drop=True)