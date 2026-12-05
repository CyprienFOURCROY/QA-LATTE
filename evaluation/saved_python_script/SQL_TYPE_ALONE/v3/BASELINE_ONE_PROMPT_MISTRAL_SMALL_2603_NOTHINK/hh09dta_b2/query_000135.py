import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1
    crh_filtered = df_ah[df_ah['crh02_1'] == 1.0]

    # Filter individuals where "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    # This corresponds to se01b == 1
    se_filtered = df_se[df_se['se01b'] == 1.0]

    # Merge the filtered tables on 'folio' and 'ls'
    merged = pd.merge(crh_filtered, se_filtered, on=['folio', 'ls'], how='inner')

    # Merge with portad to get age
    final_merged = pd.merge(merged, df_portad, on=['folio', 'ls'], how='inner')

    # Calculate average age
    avg_age = final_merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})