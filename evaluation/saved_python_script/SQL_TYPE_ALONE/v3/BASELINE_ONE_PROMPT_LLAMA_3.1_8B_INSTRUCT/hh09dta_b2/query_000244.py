import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Group by 'State' and calculate the average of 'inr03c' (Last 12 months quantity sold: meat)
    # Replace missing values with 0
    avg_meat_sold = df_in.groupby('ent')['inr03c'].transform(lambda x: x.fillna(0).mean())

    # Return the result as a one-row DataFrame
    return pd.DataFrame({"average_meat_sold": [avg_meat_sold.mean()]})