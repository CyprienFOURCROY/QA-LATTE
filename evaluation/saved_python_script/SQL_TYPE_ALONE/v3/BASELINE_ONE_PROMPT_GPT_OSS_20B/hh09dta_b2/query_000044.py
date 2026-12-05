import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df = df_ah.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    household_max = df.groupby(['folio', 'ent'])['ah04a_2'].max().reset_index()
    state_max = household_max.groupby('ent')['ah04a_2'].max().reset_index()
    state_max = state_max.rename(columns={'ent': 'State', 'ah04a_2': 'max_value_living_house'})
    state_max = state_max.sort_values('max_value_living_house', ascending=False).head(5)
    return state_max