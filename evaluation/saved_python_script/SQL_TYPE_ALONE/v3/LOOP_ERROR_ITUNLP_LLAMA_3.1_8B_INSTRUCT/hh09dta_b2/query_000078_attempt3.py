import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value" 
    # and for which the answer to "Last 12 months amount received scholarship not progresa?" is "Value in pesos" 
    # and whose "Last 12 months money value in pesos owed credit/loans" is greater than 0
    filtered_df = df_in[(df_in['crh02_1'] == 1) & (df_in['in01b_1'] == 1) & (df_in['crh02_2'] > 0)]

    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on='folio')

    # Group the merged households by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby('ent')['edad'].mean().reset_index()

    # Filter the grouped households for which the average "Age Interviewed" is greater than 40
    filtered_grouped_df = grouped_df[grouped_df['edad'] > 40]

    # Sort the filtered grouped households by the total "Last 12 months money value in pesos owed credit/loans" in descending order
    sorted_df = filtered_grouped_df.merge(filtered_df.groupby('ent')['crh02_2'].sum().reset_index(), on='ent').sort_values(by='crh02_2', ascending=False)

    # Select the top 5 households with the highest total "Last 12 months money value in pesos owed credit/loans"
    top_5_df = sorted_df.nlargest(5, 'crh02_2')[['ent', 'crh02_2', 'edad']]

    # Calculate the total "Last 12 months money value in pesos owed credit/loans" for each "State"
    total_crh02_2 = top_5_df.groupby('ent')['crh02_2'].sum().reset_index()

    # Merge the total "Last 12 months money value in pesos owed credit/loans" with the top 5 households
    final_df = pd.merge(top_5_df, total_crh02_2, on='ent')

    # Rename the columns for clarity
    final_df = final_df.rename(columns={'crh02_2_x': 'total_crh02_2', 'crh02_2_y': 'average_crh02_2'})

    # Return the final DataFrame
    return final_df