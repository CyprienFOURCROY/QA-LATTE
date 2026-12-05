import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca
    df_oaxaca = df_portad[df_portad["ent"] == 20].merge(df_ah, on=["folio", "ls"], how="inner")
    df_oaxaca = df_oaxaca.merge(df_nna, on="folio", how="inner")

    # Filter for HHM owns/shares non-ag business = Yes (nna01 == 1)
    # Note: nna01 is 1 for Yes, 2 for No. We ignore missing values.
    df_filtered = df_oaxaca[df_oaxaca["nna01"] == 1].copy()

    # Calculate average "Value living house" (ah04a_2) for this subset
    # Ignore missing values (NaN)
    avg_value = df_filtered["ah04a_2"].mean()

    # Filter for Value living house > average
    df_result = df_filtered[df_filtered["ah04a_2"] > avg_value]

    # Select required columns and rename
    df_result = df_result[["folio", "ah04a_2"]].copy()
    df_result.columns = ["Household ID", "Value living house"]

    # Sort by Value living house descending and take top 4
    df_result = df_result.sort_values(by="Value living house", ascending=False).head(4)

    return df_result