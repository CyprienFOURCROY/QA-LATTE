import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households where "Last 12 months HHM produce/sell canned goods" is "Yes" (1)
    canned_goods = df_inr[df_inr["inr02b"] == 1.0]

    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is "Yes" (1)
    farming_land = df_su[df_su["su01"] == 1.0]

    # Filter households where "Value financial assets/afores?" is "Yes" (1)
    financial_assets = df_ah[df_ah["ah03h"] == 1.0]

    # Merge the filtered dataframes on 'folio'
    merged = canned_goods.merge(farming_land, on="folio", how="inner").merge(financial_assets, on="folio", how="inner")

    # Merge with portad to get 'edad' and 'ent'
    result = merged.merge(df_portad, on="folio", how="inner")

    # Group by 'ent' (state) and calculate average 'edad' and count
    grouped = result.groupby("ent").agg(
        average_age=("edad", "mean"),
        household_count=("folio", "size")
    ).reset_index()

    # Sort by average_age descending and take top 5
    top5 = grouped.sort_values("average_age", ascending=False).head(5)

    return top5