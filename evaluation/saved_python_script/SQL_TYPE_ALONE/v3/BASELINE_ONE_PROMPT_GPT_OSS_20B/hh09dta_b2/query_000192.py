import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_se, on="folio", how="inner").merge(df_su, on="folio", how="inner")
    
    # Filter for Individual ID '01'
    df = df[df["ls"] == "01"]
    
    # Condition: Last 5 years HH: disease/accident/hospital HHM? (se01b) == 1 (Yes)
    df = df[df["se01b"] == 1]
    
    # Condition: Parcels/Owned Land (su22a_1) == 1 (Yes)
    df = df[df["su22a_1"] == 1]
    
    # Compute average age for households with Individual ID '01', se01b == 1, su22a_1 == 3 (No)
    df_no = df_portad.merge(df_se, on="folio", how="inner").merge(df_su, on="folio", how="inner")
    df_no = df_no[(df_no["ls"] == "01") & (df_no["se01b"] == 1) & (df_no["su22a_1"] == 3)]
    avg_age = df_no["edad"].mean()
    
    # Filter for households with age >= avg_age
    df = df[df["edad"] >= avg_age]
    
    # Select required columns
    result = df[["folio", "edad", "ent"]].rename(columns={"folio": "Household ID", "edad": "Age Interviewed", "ent": "State"})
    
    return result