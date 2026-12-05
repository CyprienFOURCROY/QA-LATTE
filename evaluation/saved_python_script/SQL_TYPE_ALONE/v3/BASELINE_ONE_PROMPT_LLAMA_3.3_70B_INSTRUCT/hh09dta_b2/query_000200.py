import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad, df_se, on='folio')

    # Filter the households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_filtered = df_merged[df_merged['se01d'] == 1.0]

    # Group by 'ent' and calculate the average 'edad'
    df_grouped = df_filtered.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    # Filter the groups whose average 'edad' is greater than the average 'edad' over all households
    avg_edad_all = df_portad['edad'].mean()
    df_filtered_groups = df_grouped[df_grouped['mean'] > avg_edad_all]

    # Sort the groups by 'mean' in descending order and select the top 5
    df_top_5 = df_filtered_groups.sort_values(by='mean', ascending=False).head(5)

    # Rename the columns
    df_top_5 = df_top_5.rename(columns={'ent': 'State', 'mean': 'Average Age Interviewed', 'count': 'Number of Households'})

    return df_top_5