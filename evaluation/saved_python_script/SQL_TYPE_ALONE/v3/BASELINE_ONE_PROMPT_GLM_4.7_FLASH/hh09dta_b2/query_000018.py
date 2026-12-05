import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Merge the three tables on the common key 'folio'
    merged = df_crh.merge(df_se, on="folio").merge(df_portad, on="folio")

    # Filter the merged dataframe based on the conditions:
    # 1. State is Oaxaca (ent == 20.0)
    # 2. Last 5 years HH: lost viv/neg natural disaster is Yes (se01d == 1.0)
    # 3. Last 12 months money owed credit/loans is Value (crh02_1 == 1.0)
    filtered = merged[
        (merged["ent"] == 20.0) &
        (merged["se01d"] == 1.0) &
        (merged["crh02_1"] == 1.0)
    ]

    # Calculate the average of 'crh02_2' ignoring missing values
    avg_debt = filtered["crh02_2"].mean(skipna=True)
    count = len(filtered)

    return pd.DataFrame({
        "average_debt": [avg_debt],
        "count": [count]
    })