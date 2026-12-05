import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two dataframes on 'folio' and 'ls'
    df_merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'])

    # Filter the dataframe for households that own a motor vehicle
    df_motor_vehicle = df_merged[df_merged['ah03d'] == 1]

    # Group the dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    df_grouped = df_motor_vehicle.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    # Filter the dataframe for states with at least 5 households
    df_filtered = df_grouped[df_grouped['count'] >= 5]

    # Sort the dataframe by 'mean' in descending order and select the top 5 states
    df_sorted = df_filtered.sort_values(by='mean', ascending=False).head(5)

    # Rename the columns
    df_sorted = df_sorted.rename(columns={'ent': 'State', 'mean': 'Average Age', 'count': 'Number of Households'})

    return df_sorted