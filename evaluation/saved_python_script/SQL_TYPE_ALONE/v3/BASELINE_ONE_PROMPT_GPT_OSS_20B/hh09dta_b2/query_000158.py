import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    
    df_portad_filt = df_portad[df_portad["edad"] > 18]
    df_in_filt = df_in[df_in["in02a10"] > 0]
    df_ah_filt = df_ah[df_ah["ah03d"] == 1]
    
    df_merge = df_portad_filt.merge(df_in_filt, on="folio", how="inner")
    df_merge = df_merge.merge(df_ah_filt, on=["folio", "ls"], how="inner")
    
    return df_merge