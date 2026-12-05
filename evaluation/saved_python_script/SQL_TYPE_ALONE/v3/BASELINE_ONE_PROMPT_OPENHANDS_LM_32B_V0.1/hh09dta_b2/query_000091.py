import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households with "Amount received directly Other Government Program" > 0
    filtered_households = df_in[df_in["in02a10"] > 0]["folio"].unique()

    # Get relevant data from portad and ah tables
    portad_filtered = df_portad[df_portad["folio"].isin(filtered_households)]
    ah_filtered = df_ah[df_ah["folio"].isin(filtered_households)]

    # Merge portad and ah tables on folio
    merged_data = pd.merge(portad_filtered, ah_filtered, on="folio")

    # Filter out rows where "Value living house" is missing
    merged_data = merged_data[merged_data["ah04a_1"] == 1]

    # Calculate average "Value living house" per state
    result = (
        merged_data
        .groupby("ent")
        .agg({"ah04a_2": "mean", "folio": "count"})
        .reset_index()
        .rename(columns={"ah04a_2": "avg_value_living_house", "folio": "num_households"})
    )

    # Filter states with average "Value living house" >= 50000
    result = result[result["avg_value_living_house"] >= 50000]

    # Sort by average "Value living house" in descending order and get top 5
    result = result.sort_values(by="avg_value_living_house", ascending=False).head(5)

    return result