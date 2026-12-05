import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]
    df_portad = tables["ii_portad"]

    # Filter households where HHM owns motor vehicle
    df_ah_filtered = df_ah[df_ah['ah03d'] == 1]

    # Merge with su table to get expense in seeds
    df_ah_su = pd.merge(df_ah_filtered, df_su, on='folio')

    # Merge with portad table to get state
    df_ah_su_portad = pd.merge(df_ah_su, df_portad, on='folio')

    # Fill missing values with 0
    df_ah_su_portad['su234'] = df_ah_su_portad['su234'].fillna(0)

    # Group by state and calculate average expense in seeds
    df_avg_expense = df_ah_su_portad.groupby('ent')['su234'].mean().reset_index()

    # Sort by average expense in descending order and get top 10
    df_top_10 = df_avg_expense.sort_values(by='su234', ascending=False).head(10)

    return df_top_10