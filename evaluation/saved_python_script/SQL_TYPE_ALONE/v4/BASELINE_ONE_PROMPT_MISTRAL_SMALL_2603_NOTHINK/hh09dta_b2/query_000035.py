import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households where "District guards whites/paramilitaries?" is "Yes" (vlh01g == 1)
    mask_vlh01g = df_vlh["vlh01g"] == 1.0
    households_paramilitaries = df_vlh[mask_vlh01g]["folio"]

    # Filter households where "Do not know help HH events" is 11 (se05_1k == 11)
    mask_se05_1k = df_se["se05_1k"] == 11.0
    households_help_11 = df_se[mask_se05_1k]["folio"]

    # Intersection of households satisfying both conditions
    valid_households = households_paramilitaries[households_paramilitaries.isin(households_help_11)]

    # Merge with portad to get state and age
    merged = pd.merge(valid_households.to_frame(name="folio"), df_portad, on="folio", how="inner")

    # Calculate average age over all households
    avg_age_all = df_portad["edad"].mean()

    # Filter households with average age > overall average
    filtered = merged[merged["edad"] > avg_age_all]

    # Group by state and calculate average age
    result = filtered.groupby("ent")["edad"].mean().reset_index()

    # Sort by average age descending and take top 5
    result = result.sort_values("edad", ascending=False).head(5)

    return result