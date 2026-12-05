import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Map column names based on schema and metadata
    # "Last 5 years HH: lost total crop" -> se01e
    # "Sold good HH events" -> se05_1b
    # "Age in which he arrived in house?" -> vlh03

    # Filter for households where "Last 5 years HH: lost total crop" is "Yes" (1)
    # Note: The sample shows 'nan' for many values, so we must handle missing data carefully.
    # The condition is se01e == 1.
    df_lost_crop_yes = df_se[df_se['se01e'] == 1]

    # Filter for households where "Sold good HH events" is "Sold any asset" (2)
    # We need to intersect this with the previous set.
    df_filtered = df_lost_crop_yes[df_lost_crop_yes['se05_1b'] == 2]

    # Calculate the average "Age in which he arrived in house?" (vlh03)
    # over all households whose "Last 5 years HH: lost total crop" is "No" (3).
    # Ignore missing values.
    df_lost_crop_no = df_se[df_se['se01e'] == 3]
    avg_age_arrival = df_lost_crop_no['vlh03'].mean()

    # Filter the already filtered dataframe for those where age > avg_age_arrival
    # We need to join with vlh table to get vlh03.
    # First, merge df_filtered with df_vlh on 'folio'
    df_merged = df_filtered.merge(df_vlh, on='folio', how='inner')

    # Apply the age condition
    df_result = df_merged[df_merged['vlh03'] > avg_age_arrival]

    # Select the required columns
    # "Household ID" -> folio
    # "Last 5 years HH: lost total crop" -> se01e
    # "Sold good HH events" -> se05_1b
    # "Age in which he arrived in house?" -> vlh03
    df_output = df_result[['folio', 'se01e', 'se05_1b', 'vlh03']]

    return df_output