import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Calculate the average age
    avg_age = df_portad["edad"].mean()

    # Filter households where the answer to "HHM owns electronic device?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03e_1"] == 1]

    # Filter households where the "Age Interviewed" is greater than the average "Age Interviewed"
    df_portad_filtered = df_portad[df_portad["edad"] > avg_age]

    # Merge the two filtered DataFrames on "folio"
    df_merged = pd.merge(df_ah_filtered, df_portad_filtered, on="folio")

    # Filter the merged DataFrame to get the top 9 households with the highest "Age Interviewed"
    df_top_9 = df_merged.nlargest(9, "edad")

    # Select the required columns
    df_result = df_top_9[["folio", "edad", "vlh04"]]

    return df_result