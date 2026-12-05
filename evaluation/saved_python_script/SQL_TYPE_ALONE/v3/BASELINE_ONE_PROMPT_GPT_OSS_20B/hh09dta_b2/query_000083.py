import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    
    # Filter by state Oaxaca (ent == 20)
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Filter by amount received directly Other Government Program > 0
    df_in_other_prog = df_in[df_in["in02a10"] > 0]
    
    # Filter by unemployment/failure com HHM == Yes (se01c == 1)
    df_se_unemployment = df_se[df_se["se01c"] == 1]
    
    # Filter by Value electronic device? == Yes (ah04e_1 == 1)
    df_ah_electronic_yes = df_ah[df_ah["ah04e_1"] == 1]
    
    # Merge on folio
    df = df_portad_oaxaca.merge(df_in_other_prog, on="folio", how="inner")
    df = df.merge(df_se_unemployment, on="folio", how="inner")
    df = df.merge(df_ah_electronic_yes[["folio", "ah04e_2"]], on="folio", how="inner")
    
    # Compute average value per household and count households
    household_values = df.groupby("folio")["ah04e_2"].mean()
    avg_value = household_values.mean()
    count_households = household_values.count()
    
    return pd.DataFrame(
        {
            "average_value_electronic_device": [avg_value],
            "household_count": [count_households]
        }
    )