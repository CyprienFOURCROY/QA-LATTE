import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_portad_filtered = df_portad[df_portad['rel'] == 20]
    state_counts = df_portad_filtered['ent'].value_counts().head(5)
    return pd.DataFrame({'State': state_counts.index, 'Number of Households': state_counts.values})