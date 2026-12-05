import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    household_age = df_portad.groupby('folio')['edad'].mean().reset_index(name='household_age')
    household_state = df_portad.groupby('folio')['ent'].first().reset_index(name='ent')
    merged = household_age.merge(household_state, on='folio')
    result = merged.groupby('ent')['household_age'].mean().reset_index(name='average_age')
    return result