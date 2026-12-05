import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Calculate average age
    avg_age = df_portad["edad"].mean()

    # Filter households that own non-ag business and have entered rob house/business/parcel since 2005
    filtered_df = df_nna.merge(df_vlh, on="folio")
    filtered_df = filtered_df.merge(df_portad, on="folio")
    filtered_df = filtered_df[(filtered_df["nna01"] == 1) & (filtered_df["vlh18a"] > 0) & (filtered_df["edad"] > avg_age)]

    # Select required columns
    result_df = filtered_df[["folio", "edad", "nna01", "vlh18a"]]

    # Sort by age in descending order
    result_df = result_df.sort_values(by="edad", ascending=False)

    # Return the top 9 rows
    return result_df.head(9)