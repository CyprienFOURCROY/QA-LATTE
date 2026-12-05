import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]

    avg_age = df_portad['edad'].mean()
    filtered_portad = df_portad[df_portad['edad'] > avg_age]

    merged_vlh = pd.merge(filtered_portad, df_vlh, on='folio', how='inner')
    merged_se = pd.merge(merged_vlh, df_se, on='folio', how='inner')
    merged_in = pd.merge(merged_se, df_in, on='folio', how='inner')

    condition = (
        (merged_in['su021'] == 1) &
        (merged_se['se01a'] == 1) &
        (merged_in['in01e_1'] == 1)
    )

    filtered_households = merged_in[condition]

    filtered_vlh = pd.merge(filtered_households, df_vlh[['folio', 'vlh08c']], on='folio', how='inner')

    result = filtered_vlh.groupby('vlh08c').size().reset_index(name='count')

    return result