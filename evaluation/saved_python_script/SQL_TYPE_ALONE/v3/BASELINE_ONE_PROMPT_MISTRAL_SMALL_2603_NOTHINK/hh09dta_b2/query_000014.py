import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # Filter households with 'Number of times robbed in HH' > 0 (vlh13 > 0)
    robbed_households = merged[merged['vlh13'] > 0]

    # Group by 'ent' (State) and calculate average 'edad' (Age Interviewed)
    avg_age_by_state = robbed_households.groupby('ent')['edad'].mean().reset_index()

    # Sort by average age descending and take top 5 states
    top_5_states = avg_age_by_state.sort_values('edad', ascending=False).head(5)

    # Rename columns for clarity
    result = top_5_states.rename(columns={'ent': 'State', 'edad': 'Average_Age_Interviewed'})

    return result