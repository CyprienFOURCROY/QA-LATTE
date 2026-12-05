import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Calculate the average age interviewed
    avg_age = df_portad["edad"].mean()

    # Filter households where HHM owns electronic device and age is greater than average
    filtered_households = df_ah[df_ah["ah03e"] == 1]["folio"].unique()
    filtered_df = df_portad[df_portad["folio"].isin(filtered_households) & (df_portad["edad"] > avg_age)]

    # Get the top 9 households with highest age
    top_9 = filtered_df.nlargest(9, "edad")

    # Merge with vlh to get feel safe at home
    result = pd.merge(top_9, df_vlh[["folio", "vlh04"]], on="folio", how="left")

    # Rename columns for clarity
    result = result.rename(columns={"vlh04": "feel_safe_at_home"})

    return result[["folio", "edad", "feel_safe_at_home"]]