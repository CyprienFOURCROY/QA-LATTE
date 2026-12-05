import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter df_crh for "Last 12 months money owed credit/loans" is "Value"
    # Column: crh02_1. Value 1 means "Value".
    mask_crh = df_crh["crh02_1"] == 1.0

    # Filter df_se for "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    # Column: se01b. Value 1 means "Yes".
    mask_se = df_se["se01b"] == 1.0

    # Merge the two filtered datasets on 'folio'
    # We need to ensure we are matching the same household across both tables.
    # Since the sample shows 'folio' is the unique identifier for households.
    merged = df_portad.merge(
        df_crh[mask_crh][["folio"]],
        on="folio",
        how="inner"
    ).merge(
        df_se[mask_se][["folio"]],
        on="folio",
        how="inner"
    )

    # Calculate the average of 'edad'
    if len(merged) == 0:
        return pd.DataFrame({"average_age": [np.nan]})

    avg_age = merged["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})