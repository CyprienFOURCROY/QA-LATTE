import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # 1. Join tables
    df = pd.merge(df_portad, df_ah, on='folio', how='inner')
    df = pd.merge(df, df_crh, on='folio', how='inner')

    # 2. Calculate the average "Age Interviewed" (edad) for households where "HHM owns motor vehicle?" (ah03d) is "No" (3)
    df_no_vehicle = df[df['ah03d'] == 3]
    avg_age_no_vehicle = df_no_vehicle['edad'].mean()

    # Handle case where average might be NaN (though unlikely given the dataset structure)
    if pd.isna(avg_age_no_vehicle):
        # If no households exist with ah03d=3, we cannot compute the required average.
        # In a real scenario, this might require specific handling, but for counting, 
        # we proceed assuming the comparison will fail or result in 0 if the condition is impossible.
        # We set a very low threshold or handle it based on context. 
        # Since the question requires comparison, if the denominator is zero, the result set is empty.
        avg_age_no_vehicle = -np.inf 

    # 3. Identify households meeting the criteria:
    # a) "HHM owns motor vehicle?" is "Yes" (ah03d = 1)
    # b) "Last 12 months money owed credit/loans" is "Value" (crh02_1 = 1)
    # c) "Age Interviewed" (edad) is greater than avg_age_no_vehicle
    
    target_households = df[
        (df['ah03d'] == 1) & 
        (df['crh02_1'] == 1) & 
        (df['edad'] > avg_age_no_vehicle)
    ]

    # 4. Count the total number of households
    count = len(target_households)

    return pd.DataFrame({"count": [count]})