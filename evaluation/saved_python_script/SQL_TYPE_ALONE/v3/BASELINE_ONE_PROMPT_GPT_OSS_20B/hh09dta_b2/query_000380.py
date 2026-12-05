import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    
    # Keep only households with non-ag business ownership
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Compute maximum age per household
    max_age = df_portad.groupby("folio", as_index=False)["edad"].max()
    max_age.rename(columns={"edad": "max_edad"}, inplace=True)
    
    # Merge to get households with non-ag business and their max age
    df_merged = pd.merge(df_nna_yes, max_age, on="folio", how="inner")
    
    # Select top 4 households by max age
    top_folios = (
        df_merged.sort_values("max_edad", ascending=False)
        .head(4)["folio"]
        .unique()
    )
    
    # Filter all tables to these households
    df_portad_top = df_portad[df_portad["folio"].isin(top_folios)]
    df_se_top = df_se[df_se["folio"].isin(top_folios)]
    df_ah_top = df_ah[df_ah["folio"].isin(top_folios)]
    
    # Merge all tables on folio
    df_result = pd.merge(df_portad_top, df_se_top, on="folio", how="inner", suffixes=("", "_se"))
    df_result = pd.merge(df_result, df_ah_top, on="folio", how="inner", suffixes=("", "_ah"))
    df_result = pd.merge(df_result, df_nna_yes, on="folio", how="inner", suffixes=("", "_nna"))
    
    return df_result