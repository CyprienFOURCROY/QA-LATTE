import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_crh = df_crh[(df_crh['crh02_1'] == 1) & (df_crh['crh02_2'].notna())]

    df_crh_avg = tables["ii_crh"]
    df_crh_avg = df_crh_avg[(df_crh_avg['crh03_1'] == 1) & (df_crh_avg['crh03_2'].notna())]
    avg_paid = df_crh_avg['crh03_2'].mean()

    df_crh = df_crh[df_crh['crh02_2'] > avg_paid]
    df_crh = df_crh.nlargest(5, 'crh02_2')

    result = df_crh[['folio', 'crh02_1', 'crh02_2', 'crh03_1', 'crh03_2']]
    return result