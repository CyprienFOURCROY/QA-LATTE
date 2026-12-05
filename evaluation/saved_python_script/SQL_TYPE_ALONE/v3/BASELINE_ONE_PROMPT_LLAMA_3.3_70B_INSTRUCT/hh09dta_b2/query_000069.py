import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Merge the tables on 'folio'
    merged_df = pd.merge(df_se, df_portad, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = merged_df[merged_df['se01d'] == 1.0]

    # Group by 'ent' and calculate the average of 'crh04_2'
    avg_debts = filtered_df.groupby('ent')['crh04_2'].mean().reset_index()

    # Sort the averages in descending order and get the top 10
    top_10 = avg_debts.sort_values(by='crh04_2', ascending=False).head(10)

    return top_10