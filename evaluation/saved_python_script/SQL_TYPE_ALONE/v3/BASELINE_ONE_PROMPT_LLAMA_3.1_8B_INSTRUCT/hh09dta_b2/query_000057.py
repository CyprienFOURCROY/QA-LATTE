import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Calculate average age
    avg_age = df_portad["edad"].mean()

    # Filter households where HHM owns/shares non-ag business is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Filter households where Total times entered rob house/business/parcel since 2005 is greater than 0
    df_vlh_robbed = df_vlh[df_vlh["vlh18a"] > 0]

    # Merge the two filtered DataFrames on Household ID
    df_merge = pd.merge(df_nna_yes, df_vlh_robbed, on="folio")

    # Filter households where Age Interviewed is greater than the average Age Interviewed
    df_merge = df_merge[df_merge["edad"] > avg_age]

    # Sort the DataFrame by Age Interviewed in descending order
    df_merge = df_merge.sort_values(by="edad", ascending=False)

    # Select the top 9 households
    df_merge = df_merge.head(9)

    # Select the required columns
    df_merge = df_merge[["folio", "edad", "nna01", "vlh18a"]]

    return df_merge