import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter for households that produce/sell dairy food (inr02a == 1)
    dairy_yes = df_inr[df_inr['inr02a'] == 1]

    # Filter for households with owned land parcels (su021 == 1)
    land_yes = df_su[df_su['su021'] == 1]

    # Merge to find households satisfying both conditions
    df_cond = pd.merge(dairy_yes, land_yes, on='folio', how='inner')

    # Calculate average expense in tractor rental for this subset (ignoring NaNs)
    avg_expense = df_cond['su231'].mean()

    # Filter households where expense > average expense
    df_cond2 = df_cond[df_cond['su231'] > avg_expense]

    # Merge with portad to get age information
    df_final = pd.merge(df_cond2, df_portad, on='folio', how='inner')

    # Calculate average age
    avg_age = df_final['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})