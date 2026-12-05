import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is "Yes" and "HHM owns electronic device?" is "Yes"
    df_filtered = df_su[df_su["su01"] == 1].merge(df_ah[df_ah["ah03e"] == 1], on="folio")

    # Replace missing values with 0
    df_filtered["ah04e_2"] = df_filtered["ah04e_2"].fillna(0)

    # Group by "Parcels/Owned Land" and calculate average "Value electronic device" and average "# Total plots/pieces of land"
    df_grouped = df_filtered.groupby("su021").agg({
        "ah04e_2": "mean",
        "su03": "mean",
        "folio": "count"
    }).reset_index()

    # Rename columns
    df_grouped = df_grouped.rename(columns={
        "ah04e_2": "avg_value_electronic_device",
        "su03": "avg_total_plots",
        "folio": "num_households"
    })

    # Filter out households with missing "Parcels/Owned Land"
    df_grouped = df_grouped[df_grouped["su021"].notna()]

    # Sort by average "Value electronic device" in descending order and select top 5
    df_result = df_grouped.sort_values("avg_value_electronic_device", ascending=False).head(5)

    return df_result