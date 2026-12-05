import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business is "Yes"
    owns_business = df_nna[df_nna["nna01"] == 1.0]

    # Filter households where HHM owns/shares non-ag business is "No"
    no_business = df_nna[df_nna["nna01"] == 2.0]

    # Calculate average age for households with no business
    avg_age_no_business = df_portad[df_portad["folio"].isin(no_business["folio"])]["edad"].mean()

    # Get households with business and age > average age of no business households
    result = df_portad[
        (df_portad["folio"].isin(owns_business["folio"])) &
        (df_portad["edad"] > avg_age_no_business)
    ]

    # Merge with nna to get the business ownership status
    result = result.merge(
        owns_business[["folio", "nna01"]],
        on="folio",
        how="left"
    )

    # Select and rename columns
    result = result[["folio", "edad", "nna01"]].rename(
        columns={"folio": "Household ID", "edad": "Age Interviewed", "nna01": "HHM owns/shares non-ag business"}
    )

    return result