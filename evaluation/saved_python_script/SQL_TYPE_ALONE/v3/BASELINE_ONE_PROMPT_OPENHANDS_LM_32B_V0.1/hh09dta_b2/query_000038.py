import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households that produce/sell dairy food and have owned land
    filtered_df = df_inr.merge(df_portad, on='folio').merge(df_su, on='folio')
    filtered_df = filtered_df[(filtered_df['inr02a'] == 1) & (filtered_df['su021'] == 1)]

    # Calculate the average expense in tractor rental
    avg_tractor_rental = filtered_df['su235'].mean()

    # Filter households with expense in tractor rental greater than the average
    final_df = filtered_df[filtered_df['su235'] > avg_tractor_rental]

    # Calculate the average age interviewed
    avg_age = final_df['edad'].mean()

    return pd.DataFrame(
        {"average_age": [avg_age]}
    )