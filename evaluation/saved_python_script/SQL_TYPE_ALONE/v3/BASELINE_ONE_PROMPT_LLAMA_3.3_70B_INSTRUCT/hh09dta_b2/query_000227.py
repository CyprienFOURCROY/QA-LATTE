import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households that own a living house and have a value for it
    df_ah_filtered = df_ah[(df_ah['ah03a'] == 1) & (~df_ah['ah04a_1'].isna())]

    # Filter households that own a motor car
    df_ah_motor_car = df_ah[(df_ah['ah03d1'] == 1) & (~df_ah['ah04d1_1'].isna())]

    # Calculate the average value of living houses for households that own a motor car
    avg_value_living_house = df_ah_motor_car['ah04a_2'].mean()

    # Filter households that own a living house and have a value greater than the average
    df_ah_filtered_avg = df_ah_filtered[df_ah_filtered['ah04a_2'] > avg_value_living_house]

    # Merge with the portad table to get the age interviewed
    df_merged = pd.merge(df_ah_filtered_avg, df_portad, on='folio')

    # Sort by age interviewed in descending order and get the top 9 households
    df_sorted = df_merged.sort_values(by='edad', ascending=False).head(9)

    # Return the household ID and age interviewed
    return df_sorted[['folio', 'edad']]