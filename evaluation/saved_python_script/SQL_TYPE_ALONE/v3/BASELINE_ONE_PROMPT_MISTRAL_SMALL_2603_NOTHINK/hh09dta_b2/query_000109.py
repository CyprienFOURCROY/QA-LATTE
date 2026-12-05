import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house (ah03a == 1)
    owns_living_house = df_ah[df_ah['ah03a'] == 1.0]

    # Merge with portad to get age and state information
    merged = pd.merge(
        owns_living_house,
        df_portad,
        on=['folio', 'ls'],
        how='inner'
    )

    # Group by state and calculate average age
    result = merged.groupby('ent')['edad'].mean().reset_index()

    # Rename columns for clarity
    result.columns = ['state', 'average_age']

    return result