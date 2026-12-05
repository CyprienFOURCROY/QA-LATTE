import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    # Filter households where "Entered force rob in HH: Yes, into the dwelling you currently live in" is Yes
    robbed_current_dwelling = df_vlh[df_vlh['vlh12a'] == 1]

    # Filter households where "Borrowed helped HH events" is Borrowed
    borrowed_help = df_su[df_su['su05_1a'] == 1]

    # Merge the two filtered dataframes on 'folio'
    merged = pd.merge(robbed_current_dwelling, borrowed_help, on='folio', how='inner')

    # Merge with portad to get age and state information
    merged = pd.merge(merged, df_portad, on='folio', how='inner')

    # Calculate the overall average age
    overall_avg_age = merged['edad'].mean()

    # Group by state and calculate average age
    state_avg_age = merged.groupby('ent')['edad'].mean().reset_index()

    # Filter states where average age > overall average age
    result = state_avg_age[state_avg_age['edad'] > overall_avg_age]

    return result