import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca
    df_oaxaca = df_portad[df_portad["ent"] == 20].copy()

    # Filter for "Last 5 years HH: lost viv/neg natural disaster" == Yes (1)
    # Column is se02da_1
    df_se_filtered = df_se[df_se["se02da_1"] == 1.0].copy()

    # Filter for "Entered force rob in HH: Yes, into the dwelling you currently live in" == Yes (1)
    # Column is vlh12a
    df_vlh_filtered = df_vlh[df_vlh["vlh12a"] == 1.0].copy()

    # Merge all tables on folio
    df_merged = df_oaxaca.merge(df_se_filtered, on="folio", how="inner")
    df_merged = df_merged.merge(df_vlh_filtered, on="folio", how="inner")

    # Calculate average age over all households in this filtered set
    avg_age_filtered = df_merged["edad"].mean()

    # Filter for Age Interviewed > average age
    df_final = df_merged[df_merged["edad"] > avg_age_filtered]

    # Calculate the average age of this final subset
    result_avg = df_final["edad"].mean()

    return pd.DataFrame({"average_age": [result_avg]})