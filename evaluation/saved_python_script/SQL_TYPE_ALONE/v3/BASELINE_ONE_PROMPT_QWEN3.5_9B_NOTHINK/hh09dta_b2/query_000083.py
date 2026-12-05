import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20.0]

    # Filter for Amount received directly Other Government Program > 0
    # Column: in02a10
    df_in_filtered = df_in[df_in["in02a10"] > 0]

    # Filter for Last 5 years HH: unemployment/failure com HHM == Yes
    # Column: se01c
    df_se_filtered = tables["ii_se"][tables["ii_se"]["se01c"] == 1.0]

    # Filter for Value electronic device? == Yes
    # Column: ah03e
    df_ah_filtered = df_ah[df_ah["ah03e"] == 1.0]

    # Merge all tables on 'folio'
    df_merged = df_oaxaca.merge(df_in_filtered, on="folio", how="inner")
    df_merged = df_merged.merge(df_se_filtered, on="folio", how="inner")
    df_merged = df_merged.merge(df_ah_filtered, on="folio", how="inner")

    # Calculate average of "Value electronic device" (ah04e_2) ignoring missing values
    avg_value = df_merged["ah04e_2"].mean()

    # Count total number of households
    total_households = len(df_merged)

    return pd.DataFrame({
        "average_value_electronic_device": [avg_value],
        "total_households": [total_households]
    })