import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    filtered = merged[merged["crh02_1"] == 1.0]

    # Group by 'ent' (State) and calculate:
    # - average of "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # - average of "Age Interviewed" (edad)
    grouped = filtered.groupby("ent").agg(
        avg_crh02_2=("crh02_2", "mean"),
        avg_edad=("edad", "mean")
    ).reset_index()

    # Sort by avg_crh02_2 descending and take top 5
    top5 = grouped.sort_values("avg_crh02_2", ascending=False).head(5)

    # Return the required columns
    result = top5[["ent", "avg_crh02_2", "avg_edad"]].rename(
        columns={"ent": "State", "avg_crh02_2": "Average_Credit_Value", "avg_edad": "Average_Age"}
    )

    return result