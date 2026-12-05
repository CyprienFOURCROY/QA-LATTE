import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]

    # Filter households that received Other Government Help (in03c_1 == 1)
    gov_help = df_in[df_in["in03c_1"] == 1.0]

    # Filter households with unemployment/failure in last 5 years (se01c == 1)
    unemployment = df_vlh[df_vlh["vlh01c"] == 1.0]

    # Merge these households
    merged = pd.merge(gov_help, unemployment, on="folio")

    # Merge with portad to get state and age
    merged = pd.merge(merged, df_portad, on="folio")

    # Group by state and calculate average age
    result = merged.groupby("ent")["edad"].mean().reset_index()

    # Sort by average age descending and take top 10 states
    result = result.sort_values("edad", ascending=False).head(10)

    # Rename columns for clarity
    result.columns = ["State", "Average_Age"]

    return result