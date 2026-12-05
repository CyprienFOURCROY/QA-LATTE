import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Merge with se and nna tables on 'folio'
    df_merged = df_oaxaca.merge(df_se, on="folio", how="inner") \
                         .merge(df_nna, on="folio", how="inner")
    
    # Filter where Last 5 years HH: lost viv/neg natural disaster is Yes (se01d == 1)
    df_lost = df_merged[df_merged["se01d"] == 1]
    
    # Compute average age
    avg_age = df_lost["edad"].mean()
    
    # Select households with age greater than average
    df_result = df_lost[df_lost["edad"] > avg_age][
        ["folio", "edad", "se01d", "nna01"]
    ].reset_index(drop=True)
    
    return df_result