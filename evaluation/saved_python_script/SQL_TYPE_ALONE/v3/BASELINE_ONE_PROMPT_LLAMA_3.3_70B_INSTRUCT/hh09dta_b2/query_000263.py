import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Merge tables
    df_merged = pd.merge(df_portad_oaxaca, df_vlh, on='folio')
    df_merged = pd.merge(df_merged, df_se, on='folio')

    # Filter households for which the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    df_merged = df_merged[df_merged['vlh08a'] == 1.0]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "No"
    df_merged = df_merged[df_merged['se01d'] == 3.0]

    # Compute average "Age Interviewed" over all these households
    avg_age = df_merged['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_filtered = df_merged[df_merged['edad'] > avg_age]

    # Compute average "Age Interviewed" over the filtered households
    avg_age_filtered = df_filtered['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age_filtered]})