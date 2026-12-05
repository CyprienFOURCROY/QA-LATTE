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
    filtered_df = df_nna[(df_nna["nna01"] == 1) & (df_vlh["vlh18a"] > 0) & (df_portad["edad"] > avg_age)]

    # Select required columns
    result_df = filtered_df[["folio", "edad", "nna01", "vlh18a"]]

    # Sort by age in descending order
    result_df = result_df.sort_values(by="edad", ascending=False)

    # Return the top 9 rows
    return result_df.head(9)