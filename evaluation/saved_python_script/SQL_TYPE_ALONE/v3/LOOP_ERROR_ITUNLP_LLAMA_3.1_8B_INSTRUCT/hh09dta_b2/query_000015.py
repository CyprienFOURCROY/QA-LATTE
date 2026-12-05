import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_nna[df_nna["nna01"] == 1]

    # Merge the filtered households with the "Age Interviewed" column from the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Compute the average "Age Interviewed" for the filtered households
    avg_age = merged_df["edad"].mean()

    # Return the average age as a one-row DataFrame
    return pd.DataFrame({"average_age": [avg_age]})