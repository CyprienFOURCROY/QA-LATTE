import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter households with "Last 5 years HH: lost viv/neg natural disaster" as "Yes" and "Last 12 months money owed credit/loans" as "Value"
    filtered_df = df_se[(df_se["se01d"] == 1) & (df_se["crh02_1"] == 1) & (~df_se["se01d"].isnull()) & (~df_se["crh02_1"].isnull())]

    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged DataFrame by the filtered households and calculate the average "Age Interviewed"
    result_df = merged_df.groupby(["se01d", "crh02_1"]).agg({"edad": "mean", "folio": "count"}).reset_index()

    # Rename the columns
    result_df = result_df.rename(columns={"edad": "average_age", "folio": "number_of_households"})

    return result_df