import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_ah = df_ah[(df_ah['ah03d1'] == 3) & (df_ah['ah04a_2'] > 0)]
    
    df_ah_yes = df_ah[df_ah['ah03d1'] == 1]
    df_ah_yes = df_ah_yes[df_ah_yes['ah04a_2'] > 0]
    
    avg_value = df_ah_yes['ah04a_2'].mean() if not df_ah_yes.empty else 0
    
    result = df_ah[(df_ah['ah04a_2'] > avg_value)]
    
    return result[['folio', 'ah03d1', 'ah04a_2']]