import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and 
    # for which the answer to "HHM owns electronic device?" is "Yes"
    filtered_df = df_su[(df_su["su01"] == 1) & (df_ah["ah03e"] == 1)]

    # Merge the filtered dataframe with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Filter households for which the answer to "Parcels/Owned Land" is not missing
    filtered_df = merged_df[merged_df["su021"] != 3]

    # Group the filtered dataframe by "Parcels/Owned Land" and calculate the average total "Value electronic device" 
    # (missing values count as 0), the average "# Total plots/pieces of land" of these households (ignoring missing values) 
    # and the number of these households
    grouped_df = filtered_df.groupby("su021")[["ah04e_2", "su03", "folio"]].agg(
        avg_value_electronic_device=("ah04e_2", lambda x: x.fillna(0).mean()),
        avg_total_plots=("su03", lambda x: x.fillna(0).mean()),
        num_households=("folio", "nunique")
    ).reset_index()

    # Rename the columns to match the expected output
    grouped_df = grouped_df.rename(columns={
        "avg_value_electronic_device": "average_total_value_electronic_device",
        "avg_total_plots": "average_total_plots",
        "num_households": "number_of_households"
    })

    # Sort the grouped dataframe by the average total "Value electronic device" in descending order and select the top 5 rows
    sorted_df = grouped_df.sort_values(by="average_total_value_electronic_device", ascending=False).head(5)

    return sorted_df