import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_su to get su01 and su231
    merged_su = pd.merge(df_su, oaxaca_households, on='folio', how='inner')

    # Filter households where su01 == 1 (HHM use a plot/land for showing/farming/vegetable is Yes)
    su01_yes = merged_su[merged_su['su01'] == 1.0]

    # Calculate average expense in chemical fertilizer for Oaxaca households
    avg_fertilizer = su01_yes['su231'].mean(skipna=True)

    # Filter households with su231 > average
    above_avg = su01_yes[su01_yes['su231'] > avg_fertilizer]

    # Sort by su231 descending and take top 10
    top_10 = above_avg.sort_values('su231', ascending=False).head(10)

    # Merge with ii_portad to get all information
    result = pd.merge(top_10, df_portad, on='folio', how='inner')

    # Merge with ii_se to get all information
    result = pd.merge(result, df_se, on='folio', how='left')

    return result