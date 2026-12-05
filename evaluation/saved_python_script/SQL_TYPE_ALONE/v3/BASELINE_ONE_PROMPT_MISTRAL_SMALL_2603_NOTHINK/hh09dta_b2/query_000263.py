import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter for Oaxaca (ent = 20)
    oaxaca_df = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_vlh to get vlh08a (robbery in last 5 years)
    merged_vlh = pd.merge(oaxaca_df, df_vlh, on='folio', how='inner')
    merged_vlh = merged_vlh[merged_vlh['vlh08a'] == 1.0]

    # Merge with ii_se to get se01d (lost viv/neg natural disaster)
    merged_se = pd.merge(merged_vlh, df_se, on='folio', how='inner')
    merged_se = merged_se[merged_se['se01d'] == 3.0]

    # Calculate initial average age (before filtering)
    initial_avg_age = merged_se['edad'].mean()

    # Filter for age > initial_avg_age
    filtered_df = merged_se[merged_se['edad'] > initial_avg_age]

    # Calculate final average age
    final_avg_age = filtered_df['edad'].mean()

    return pd.DataFrame({"average_age": [final_avg_age]})