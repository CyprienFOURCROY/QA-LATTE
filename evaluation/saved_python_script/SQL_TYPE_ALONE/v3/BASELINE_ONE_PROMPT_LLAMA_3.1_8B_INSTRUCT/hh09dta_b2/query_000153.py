import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_se_filtered = df_se[df_se["se01d"] == 1]

    # Filter households whose "Entered force rob in HH" is "Yes, into the dwelling you currently live in"
    df_se_filtered = df_se_filtered[df_se_filtered["vlh12a"] == 1]

    # Filter households whose "State" is "Oaxaca"
    df_portad_filtered = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed" over all households
    avg_age = df_portad["edad"].mean()
    df_portad_filtered = df_portad_filtered[df_portad_filtered["edad"] > avg_age]

    # Merge the filtered tables on "folio"
    df_merged = pd.merge(df_portad_filtered, df_se_filtered, on="folio")
    df_merged = pd.merge(df_merged, df_vlh, on="folio")

    # Compute the average "Age Interviewed" over the merged table
    avg_age_merged = df_merged["edad"].mean()

    # Return the average "Age Interviewed" as a one-row DataFrame
    return pd.DataFrame({"average_age": [avg_age_merged]})