import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and for which the answer to "HHM owns electronic device?" is "Yes"
    filtered_df = df_su[(df_su["su01"] == 1) & (df_ah["ah03e"] == 1)].merge(df_portad, on="folio")

    # Filter households with a valid "Parcels/Owned Land" value
    valid_parcel_df = filtered_df[filtered_df["su021"].notna()]

    # Group by "Parcels/Owned Land" and calculate average total "Value electronic device" (missing values count as 0), average "# Total plots/pieces of land" (ignoring missing values), and number of households
    parcel_grouped_df = valid_parcel_df.groupby("su021")[["ah04e_2", "su03"]].agg(
        avg_value_electronic_device=lambda x: x.fillna(0).sum(),
        avg_total_plots=lambda x: x.fillna(0).mean(),
        num_households="count"
    ).reset_index()

    # Sort by average total "Value electronic device" in descending order and select the top 5 values
    top_5_parcel_df = parcel_grouped_df.sort_values(by="avg_value_electronic_device", ascending=False).head(5)

    return top_5_parcel_df