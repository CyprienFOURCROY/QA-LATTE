import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two tables on 'folio'
    merged = pd.merge(df_portad, df_ah, on='folio', how='inner')

    # Filter for households where "HHM owns living house?" is "Yes"
    # In the schema, 'ah03a' corresponds to this question with 1=Yes, 3=No
    mask = merged['ah03a'] == 1.0
    filtered = merged[mask]

    # Group by 'ent' (State) and calculate the mean of 'edad' (Age Interviewed)
    result = filtered.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']

    return result