import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_in_filtered = df_in[df_in["in02a10"] > 0]
    
    # Filter households whose "HHM owns motor vehicle?" is "Yes"
    df_in_filtered = df_in_filtered[df_in_filtered["in01h_1"] == 1]
    
    # Filter households whose "Age Interviewed" is greater than 18
    df_portad_filtered = df_portad[df_portad["edad"] > 18]
    
    # Merge the filtered dataframes on "folio"
    df_merged = pd.merge(df_in_filtered, df_portad_filtered, on="folio")
    
    return df_merged