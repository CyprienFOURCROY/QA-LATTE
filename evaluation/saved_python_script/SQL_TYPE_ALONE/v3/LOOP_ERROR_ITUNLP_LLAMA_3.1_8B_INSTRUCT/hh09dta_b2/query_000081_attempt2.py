import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "No"
    df_ah_no_house = df_ah[df_ah["ah03a"] == 3]

    # Merge with ii_portad to get "Age Interviewed"
    df_ah_no_house = pd.merge(df_ah_no_house, df_portad, on=["folio"])

    # Group by "State" and calculate average "Age Interviewed"
    df_avg_age = df_ah_no_house.groupby("ent")["edad"].mean().reset_index()

    # Filter to get only states with at least 20 households
    df_avg_age = df_avg_age[df_avg_age["edad"].count() >= 20]

    # Sort by average "Age Interviewed" in descending order and get top 5
    df_avg_age = df_avg_age.sort_values("edad", ascending=False).head(5)

    # Rename columns
    df_avg_age = df_avg_age.rename(columns={"ent": "State", "edad": "Average Age"})

    # Add number of households
    df_avg_age["Number of Households"] = df_ah_no_house[df_ah_no_house["ent"].isin(df_avg_age["State"])].groupby("ent")["folio"].count()

    return df_avg_age