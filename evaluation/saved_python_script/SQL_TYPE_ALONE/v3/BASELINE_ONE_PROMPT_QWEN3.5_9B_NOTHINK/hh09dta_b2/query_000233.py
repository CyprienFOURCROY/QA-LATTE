import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20.0]

    # Filter for Amount received directly Other Government Program > 0
    # Column: in02a10
    df_in_filtered = df_in[df_in["in02a10"] > 0.0]

    # Filter for Expense in workers > 0
    # Column: su237
    df_su_filtered = df_su[df_su["su237"] > 0.0]

    # Merge all three tables on 'folio'
    df_merged = df_oaxaca.merge(df_in_filtered, on="folio", how="inner")
    df_merged = df_merged.merge(df_su_filtered, on="folio", how="inner")

    # Select relevant columns and sort by 'edad' descending
    result = df_merged[["edad", "folio"]]
    result = result.sort_values(by="edad", ascending=False)

    # Get top 5
    top_5 = result.head(5)

    # Return as DataFrame with specific column names if needed, or just the data
    # The question asks for the households and the age value.
    # We'll return a DataFrame with 'folio' and 'edad'
    return top_5[["folio", "edad"]]