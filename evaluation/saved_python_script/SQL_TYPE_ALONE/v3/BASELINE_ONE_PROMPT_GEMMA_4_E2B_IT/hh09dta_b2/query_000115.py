import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Step 1: Filter ii_su for "HHM use a plot/land for showing/farming/vegetable" == "Yes" (su01 = 1)
    df_su_filtered = df_su[df_su['su01'] == 1].copy()

    # Step 2: Filter ii_ah for "HHM owns electronic device?" == "Yes" (ah03e = 1)
    df_ah_filtered = df_ah[df_ah['ah03e'] == 1].copy()

    # Step 3: Merge the filtered data on 'folio'
    merged_df = pd.merge(df_su_filtered, df_ah_filtered, on='folio', how='inner')

    # Step 4: Calculate required metrics grouped by 'su021' (Parcels/Owned Land)

    # Calculate the average 'Value electronic device' (ah04e_2).
    # Note: pandas .mean() automatically ignores NaN values by default.
    avg_value_ed = merged_df.groupby('su021')['ah04e_2'].mean().reset_index()
    avg_value_ed.rename(columns={'ah04e_2': 'average_value_electronic_device'}, inplace=True)

    # Calculate the average '# Total plots/pieces of land' (su03)
    avg_su03 = merged_df.groupby('su021')['su03'].mean().reset_index()
    avg_su03.rename(columns={'su03': 'average_total_plots'}, inplace=True)

    # Calculate the number of households
    count = merged_df.groupby('su021').size().reset_index(name='household_count')

    # Step 5: Combine results
    result_df = pd.merge(avg_value_ed, avg_su03, on='su021')
    result_df = pd.merge(result_df, count, on='su021')

    # Step 6: Sort and select the top 5
    result_df_sorted = result_df.sort_values(by='average_value_electronic_device', ascending=False)
    top_5 = result_df_sorted.head(5)

    return top_5