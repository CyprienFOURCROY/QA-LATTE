import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households where House window bars street is "Yes" (vlh07b == 1)
    # and Last 5 years HH: lost viv/neg natural disaster is "Yes" (se01d == 1)
    mask_vlh = df_vlh['vlh07b'] == 1.0
    mask_se = df_se['se01d'] == 1.0

    # Merge the masks with the portad table to get the relevant households
    merged = df_portad.merge(df_vlh[df_vlh['vlh07b'] == 1.0], on='folio', how='inner')
    merged = merged.merge(df_se[df_se['se01d'] == 1.0], on='folio', how='inner')

    # Calculate the overall average age for these households
    overall_avg_age = merged['edad'].mean()

    # Filter households where average age > overall average age
    filtered = merged[merged['edad'] > overall_avg_age]

    # Group by 'ent' (State) and calculate the average age for each state
    state_avg = filtered.groupby('ent')['edad'].mean().reset_index()
    state_avg.columns = ['ent', 'avg_age']

    # Sort by average age descending and take top 5
    top5_states = state_avg.sort_values('avg_age', ascending=False).head(5)

    return top5_states