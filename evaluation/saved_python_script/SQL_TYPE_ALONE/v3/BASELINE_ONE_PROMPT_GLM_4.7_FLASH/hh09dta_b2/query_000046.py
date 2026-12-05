import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    crh = tables["ii_crh"]
    vlh = tables["ii_vlh"]

    # Filter for unsafe households (vlh04: 3=Unsafe, 4=Very unsafe)
    unsafe_mask = vlh["vlh04"].isin([3, 4])
    df_vlh = vlh[unsafe_mask]

    # Filter for households with debt value (crh02_1: 1=Value)
    debt_mask = crh["crh02_1"] == 1
    df_crh = crh[debt_mask]

    # Merge to find households that are both unsafe and have debt
    df_household = pd.merge(df_vlh, df_crh, on="folio", how="inner")

    # Merge with portad to get age and state
    df_merged = pd.merge(df_household, portad, on="folio", how="inner")

    # Calculate average age per household
    household_avg = df_merged.groupby("folio")["edad"].mean().reset_index()
    household_avg.rename(columns={"edad": "avg_age"}, inplace=True)

    # Calculate average of household averages per state (ent)
    result = household_avg.groupby("ent")["avg_age"].mean().reset_index()
    result.rename(columns={"avg_age": "average_age"}, inplace=True)

    # Sort by average_age descending and get top 10
    result = result.sort_values(by="average_age", ascending=False).head(10)

    return result