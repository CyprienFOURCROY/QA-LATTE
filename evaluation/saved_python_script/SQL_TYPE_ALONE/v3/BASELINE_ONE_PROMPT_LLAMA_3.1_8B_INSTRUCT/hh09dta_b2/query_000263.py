import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    df_vlh_robbed = df_vlh[df_vlh["vlh08a"] == 1]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "No"
    df_se_no_disaster = df_se[df_se["se01d"] == 3]

    # Merge the three dataframes
    df_merged = pd.merge(df_portad_oaxaca, df_vlh_robbed, on="folio")
    df_merged = pd.merge(df_merged, df_se_no_disaster, on="folio")

    # Compute the average "Age Interviewed" over all households
    avg_age_all = df_merged["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_merged_filtered = df_merged[df_merged["edad"] > avg_age_all]

    # Compute the average "Age Interviewed" over the filtered households
    avg_age_filtered = df_merged_filtered["edad"].mean()

    # Return the average "Age Interviewed" as a one-row DataFrame
    return pd.DataFrame({"average_age": [avg_age_filtered]})