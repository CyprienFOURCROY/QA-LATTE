import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house is "No" (ah03a == 3.0)
    no_living_house = df_ah[df_ah['ah03a'] == 3.0]

    # Merge with portad to get state information
    merged = pd.merge(no_living_house, df_portad, on=['folio', 'ls'], how='inner')

    # Calculate average value of electronic device (ah04e_2) by state
    avg_by_state = merged.groupby('ent')['ah04e_2'].mean().reset_index()

    # Filter states with average > 500 and sort descending
    result = avg_by_state[avg_by_state['ah04e_2'] > 500].sort_values('ah04e_2', ascending=False)

    return result