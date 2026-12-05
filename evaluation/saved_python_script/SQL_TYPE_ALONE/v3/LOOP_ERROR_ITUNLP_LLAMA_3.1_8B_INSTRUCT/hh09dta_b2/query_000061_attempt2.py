import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Filter households for which the answer to "Value electronic device?" is "Yes"
    df_electronic_device_yes = df_ah[
        (df_ah["ah04e_1"] == 1) | (df_ah["ah04e_1"] == 8)  # Yes or DK
    ]

    # Merge with ii_portad and ii_inr tables
    df_electronic_device_yes = pd.merge(
        df_electronic_device_yes, df_portad, on=["folio", "ls"]
    )
    df_electronic_device_yes = pd.merge(
        df_electronic_device_yes, df_inr, on=["folio", "ls"]
    )

    # Convert 'ls' column to object type to avoid merging error
    df_electronic_device_yes["ls"] = df_electronic_device_yes["ls"].astype(object)

    # Filter households with at least 50 households
    df_electronic_device_yes = df_electronic_device_yes.groupby("ent").size().reset_index(
        name="count"
    )
    df_electronic_device_yes = df_electronic_device_yes[df_electronic_device_yes["count"] >= 50]

    # Group by "State" and calculate average "Age Interviewed"
    df_electronic_device_yes = df_electronic_device_yes.merge(
        df_electronic_device_yes.groupby("ent")["edad"].mean().reset_index(),
        on="ent",
        suffixes=("", "_avg")
    )
    df_electronic_device_yes = df_electronic_device_yes.rename(columns={"edad": "count"})

    # Sort by average "Age Interviewed" in descending order and select top 10
    df_electronic_device_yes = df_electronic_device_yes.sort_values(
        by="edad_avg", ascending=False
    ).head(10)

    return df_electronic_device_yes