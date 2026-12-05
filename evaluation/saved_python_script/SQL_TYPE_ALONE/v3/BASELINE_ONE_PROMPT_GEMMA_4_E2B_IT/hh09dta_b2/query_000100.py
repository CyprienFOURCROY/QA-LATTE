import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # 1. Calculate the average "Age Interviewed" over all households
    avg_age = df_portad['edad'].mean()

    # 2. Identify households where "HHM owns electronic device?" is "Yes" (ah03e == 1)
    df_electronic = df_ah_enriched[df_ah_enriched['ah03e'] == 1]
    folio_electronic = df_electronic['folio'].unique()

    # 3. Filter households based on two conditions:
    #    a) Household ID is in the electronic device list
    #    b) Age Interviewed is greater than the overall average age
    df_filtered = df_portad[
        (df_portad['folio'].isin(folio_electronic)) &
        (df_portad['edad'] > avg_age)
    ].copy()

    # 4. Select the 9 households with the highest "Age Interviewed" from the filtered set
    df_top9 = df_filtered.sort_values(by='edad', ascending=False).head(9)

    # 5. Retrieve the required information (Household ID, Age Interviewed, Feel safe at home?)
    result = df_top9[['folio', 'edad']].copy()
    result = pd.merge(result, df_vlh[['folio', 'vlh04']], on='folio', how='left')

    return result