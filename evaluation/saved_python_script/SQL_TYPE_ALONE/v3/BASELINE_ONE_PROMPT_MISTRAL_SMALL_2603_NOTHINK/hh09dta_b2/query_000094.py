import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Merge portad and nna on folio
    merged = pd.merge(df_portad, df_nna, on="folio", how="inner")

    # Filter households where HHM owns/shares non-ag business (nna01 == 1.0)
    owns_business = merged[merged["nna01"] == 1.0]

    # Group by 'ent' (state) and calculate average age
    avg_age_by_state = owns_business.groupby("ent")["edad"].mean().reset_index()

    # Sort by average age descending and take top 5
    top5_states = avg_age_by_state.sort_values("edad", ascending=False).head(5)

    return top5_states