import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    avg_age = df_portad['edad'].mean()

    merged = pd.merge(df_portad, df_se, on='folio', how='inner')
    merged = pd.merge(merged, df_ah, on=['folio', 'ls'], how='inner')

    condition = (
        (merged['ent'] == 20.0) &
        (merged['se01d'] == 1.0) &
        (merged['edad'] > avg_age) &
        (merged['ah03d'] == 1.0)
    )

    result = merged[condition]

    return result[['folio', 'ls']]