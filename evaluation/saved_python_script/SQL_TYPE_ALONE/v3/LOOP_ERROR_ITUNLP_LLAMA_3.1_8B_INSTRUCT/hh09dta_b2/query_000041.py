import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_crh["crh02_1"] == 1)]

    # Merge the filtered households with the portad table to get the "Age Interviewed" column
    merged_df = pd.merge(filtered_df, df_portad, on=["folio"])

    # Convert 'ls' column to object type to match the type of 'ls' in df_portad
    merged_df['ls'] = merged_df['ls'].astype(object)

    # Merge the filtered households with the portad table to get the "Age Interviewed" column
    merged_df = pd.merge(merged_df, df_portad, on=["folio", "ls"])

    # Group the merged dataframe by "State" and calculate the average "Age Interviewed"
    avg_age_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter the average "Age Interviewed" to only include those whose average is greater than 30
    filtered_avg_age_df = avg_age_df[avg_age_df["edad"] > 30]

    return filtered_avg_age_df