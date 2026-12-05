import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # 1. Calculate the average "Age Interviewed" (edad) over all households
    avg_edad = df_portad['edad'].mean()

    # 2. Merge the tables on 'folio'
    df = pd.merge(df_portad, df_nna, on='folio', how='inner')

    # 3. Filter the data:
    # a) "Age Interviewed" is greater than the average "Age Interviewed"
    # b) "HHM owns/shares non-ag business" (nna01) is "Yes" (represented by 1.0)
    # c) Ignore missing values (NaNs)

    filtered_df = df[
        (df['edad'] > avg_edad) &
        (df['nna01'] == 1.0)
    ].dropna(subset=['nna02'])

    # 4. Calculate the average "Last 12 months number non-ag business owned/shared" (nna02)
    if filtered_df.empty:
        average_nna02 = np.nan
    else:
        average_nna02 = filtered_df['nna02'].mean()

    return pd.DataFrame({"average_nna02": [average_nna02]})