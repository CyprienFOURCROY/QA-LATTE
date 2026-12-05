import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where HHM owns electronic device
    df_ah_filtered = df_ah[df_ah['ah03e'] == 1]

    # Merge with ii_portad to get age and state
    df_merged = pd.merge(df_ah_filtered, df_portad, on='folio')

    # Group by state and calculate average age
    df_avg_age = df_merged.groupby('ent')['edad'].mean().reset_index()

    return df_avg_age