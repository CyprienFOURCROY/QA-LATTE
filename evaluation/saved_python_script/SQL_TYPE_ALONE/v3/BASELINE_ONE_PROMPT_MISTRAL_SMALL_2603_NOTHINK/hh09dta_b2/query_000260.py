import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where crh02_1 is 1 (Value)
    filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Calculate average of crh03_2 (Value money paid in pesos last 12 months)
    avg_value = filtered['crh03_2'].mean()

    return pd.DataFrame({"average_value_paid": [avg_value]})