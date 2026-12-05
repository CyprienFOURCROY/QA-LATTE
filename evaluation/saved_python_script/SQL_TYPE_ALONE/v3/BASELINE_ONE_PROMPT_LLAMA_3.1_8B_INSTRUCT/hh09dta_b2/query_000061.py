import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Value electronic device?" is "Yes"
    df_electronic_device_yes = df_ah[(df_ah["ah04e_1"] == 1) | (df_ah["ah04e_1"] == 8)]

    # Merge with ii_portad to get Age Interviewed
    df_electronic_device_yes = pd.merge(df_electronic_device_yes, df_portad, on=["folio", "ls"])

    # Filter households with at least 50 households
    df_electronic_device_yes = df_electronic_device_yes.groupby("ent").filter(lambda x: len(x) >= 50)

    # Group by State and calculate average Age Interviewed
    df_state_avg_age = df_electronic_device_yes.groupby("ent")["edad"].mean().reset_index()

    # Sort by average Age Interviewed in descending order and select top 10
    df_state_avg_age = df_state_avg_age.sort_values(by="edad", ascending=False).head(10)

    # Rename columns
    df_state_avg_age = df_state_avg_age.rename(columns={"ent": "State", "edad": "Average Age"})

    return df_state_avg_age