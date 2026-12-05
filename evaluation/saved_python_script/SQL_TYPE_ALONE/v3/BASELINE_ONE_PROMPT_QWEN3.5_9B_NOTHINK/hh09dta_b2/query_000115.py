import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is "Yes" (su01 == 1)
    # Note: su01 is float32, so we check for 1.0
    df_su_filtered = df_su[df_su['su01'] == 1.0]

    # Filter households where "HHM owns electronic device?" is "Yes" (ah03e == 1)
    # Note: ah03e is float32, so we check for 1.0
    df_ah_filtered = df_ah[df_ah['ah03e'] == 1.0]

    # Merge su and ah on folio to get households satisfying both conditions
    # We only need the folio column from the merge for the subsequent steps
    df_merged = df_su_filtered.merge(df_ah_filtered, on='folio', how='inner')

    # Extract the specific columns needed
    # Parcels/Owned Land: su021
    # # Total plots/pieces of land: su03
    # Value electronic device: ah04e_2
    df_result = df_merged[['folio', 'su021', 'su03', 'ah04e_2']]

    # Filter out households with missing "Parcels/Owned Land" (su021)
    # The question says "households with a missing 'Parcels/Owned Land' are left out"
    df_result = df_result.dropna(subset=['su021'])

    # Group by su021 and calculate aggregates
    # 1. Average total "Value electronic device" (missing values count as 0)
    # 2. Average "# Total plots/pieces of land" (ignoring missing values)
    # 3. Number of these households

    # For 'ah04e_2', replace NaN with 0 before averaging
    df_result['ah04e_2_clean'] = df_result['ah04e_2'].fillna(0)

    agg_df = df_result.groupby('su021').agg(
        avg_value_electronic_device=('ah04e_2_clean', 'mean'),
        avg_total_plots=('su03', 'mean'),
        num_households=('folio', 'count')
    ).reset_index()

    # Sort by avg_value_electronic_device descending and take top 5
    top_5 = agg_df.nlargest(5, 'avg_value_electronic_device')

    # Select and rename columns to match the expected output format implicitly
    # The question asks for: "Which 5 values of 'Parcels/Owned Land' ... have the highest average ... For each, also give that average, and the average '# Total plots/pieces of land' ... and number of these households."
    # So the columns should be: su021, avg_value_electronic_device, avg_total_plots, num_households
    final_df = top_5[['su021', 'avg_value_electronic_device', 'avg_total_plots', 'num_households']]

    return final_df