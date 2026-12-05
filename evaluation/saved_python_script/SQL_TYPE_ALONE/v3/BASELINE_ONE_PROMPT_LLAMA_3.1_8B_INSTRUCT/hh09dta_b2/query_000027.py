import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Get the average "Last 12 months money value in pesos owed credit/loans" (computed over all households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"; ignoring missing values)
    avg_crh02_2 = tables["ii_crh"]["crh02_2"].mean()

    # List the households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df = tables["ii_crh"][tables["ii_crh"]["crh02_2"] > avg_crh02_2]

    # For each, give "Household ID", "Last 12 months money value in pesos owed credit/loans", and "Feel safe at home?"
    result = pd.DataFrame({
        "folio": df["folio"],
        "crh02_2": df["crh02_2"],
        "vlh04": tables["ii_vlh"]["vlh04"]
    })

    return result