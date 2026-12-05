import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    # Column: in03a in ii_in
    # Value: 1 (Yes)
    mask_liconsa = df_in["in03a"] == 1

    # Filter households where "HHM owns/shares non-ag business" is "Yes"
    # Column: nna01 in ii_nna
    # Value: 1 (Yes)
    mask_business = df_nna["nna01"] == 1

    # Merge the tables on 'folio' to combine the filters
    # We need to join ii_portad (for 'ent' state) with the filtered ii_in and ii_nna
    # First, create a temporary dataframe with the combined filters
    df_combined = df_in[mask_liconsa].merge(
        df_nna[mask_business],
        on="folio",
        how="inner"
    )

    # Now merge with ii_portad to get the 'ent' (State) column
    df_final = df_combined.merge(
        df_portad,
        on="folio",
        how="inner"
    )

    # Group by 'ent' (State)
    # Calculate average of 'nna02' (Last 12 months number non-ag business owned/shared)
    # ignoring missing values (default behavior of mean)
    # Count the number of households
    result = df_final.groupby("ent").agg(
        avg_nna02=("nna02", "mean"),
        count_households=("nna02", "count")
    ).reset_index()

    # Filter for average > 0.5
    result = result[result["avg_nna02"] > 0.5]

    # Sort by avg_nna02 descending to get the highest averages first
    result = result.sort_values(by="avg_nna02", ascending=False)

    # Select the top 2 rows
    result = result.head(2)

    # Rename columns to match expected output format if necessary, 
    # but the question asks for "Which 2 values of State", "average", and "number of these households".
    # We will return a DataFrame with columns: 'State', 'average_nna02', 'count_households'
    result = result.rename(columns={
        "ent": "State",
        "avg_nna02": "average_nna02",
        "count_households": "count_households"
    })

    return result