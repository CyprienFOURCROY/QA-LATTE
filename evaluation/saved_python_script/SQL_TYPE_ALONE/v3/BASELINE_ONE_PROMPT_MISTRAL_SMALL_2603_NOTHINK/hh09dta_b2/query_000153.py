import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Calculate overall average age
    overall_avg_age = df_portad['edad'].mean()

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with se table to get households that lost home due to natural disaster
    merged_se = pd.merge(oaxaca_households, df_se, on='folio', how='inner')
    lost_viv = merged_se[merged_se['se01d'] == 1.0]

    # Merge with vlh table to get households that were robbed in current dwelling
    merged_vlh = pd.merge(lost_viv, df_vlh, on='folio', how='inner')
    robbed_current = merged_vlh[merged_vlh['vlh12a'] == 1.0]

    # Filter for ages greater than overall average
    filtered_ages = robbed_current[robbed_current['edad'] > overall_avg_age]

    # Calculate average age
    avg_age = filtered_ages['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})