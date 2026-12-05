import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and 
    # whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_ah["folio"].isin(df_nna["folio"][df_nna["nna01"] == 1]))]

    # Merge the filtered households with the "Last 12 months number non-ag business owned/shared" column
    merged_df = pd.merge(filtered_df, df_nna[["folio", "nna02"]], on="folio")

    # Filter out missing values for "Last 12 months number non-ag business owned/shared"
    merged_df = merged_df.dropna(subset=["nna02"])

    # Group by "State" and calculate the average of "Last 12 months number non-ag business owned/shared" 
    # and the number of households for each state
    result_df = merged_df.groupby("ent")["nna02"].agg(["mean", "count"]).reset_index()

    # Rename the columns
    result_df = result_df.rename(columns={"mean": "average_non_ag_business", "count": "number_of_households"})

    # Replace NaN values with 0
    result_df["average_non_ag_business"] = result_df["average_non_ag_business"].fillna(0)

    return result_df