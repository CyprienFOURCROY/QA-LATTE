import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the households whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = merged_df[merged_df['crh02_1'] == 1]

    # Group by 'ent' and calculate the average 'edad'
    avg_edad = filtered_df.groupby('ent')['edad'].mean().reset_index()

    # Sort the average ages in descending order and get the top 5
    top_5_avg_edad = avg_edad.sort_values(by='edad', ascending=False).head(5)

    return top_5_avg_edad