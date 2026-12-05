import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_crh, on='folio', how='inner')

    # Filter rows where 'se01d' (Last 5 years HH: lost viv/neg natural disaster) is 1 (Yes)
    merged = merged[merged['se01d'] == 1.0]

    # Filter rows where 'crh02_1' (Last 12 months money owed credit/loans) is 1 (Value)
    merged = merged[merged['crh02_1'] == 1.0]

    # Calculate average age and count of households
    avg_age = merged['edad'].mean()
    count = len(merged)

    # Return results as a DataFrame
    return pd.DataFrame({
        'average_age': [avg_age],
        'household_count': [count]
    })