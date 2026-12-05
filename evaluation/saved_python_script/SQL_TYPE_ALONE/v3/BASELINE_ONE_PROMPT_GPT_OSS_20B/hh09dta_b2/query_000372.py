import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]
    # Merge su and se on folio
    df = df_su.merge(df_se[['folio', 'se01d']], on='folio', how='inner')
    # Filter households with su01 == 1 (Yes), su237 > 0, se01d == 1 (Yes)
    df_filtered = df[(df['su01'] == 1) & (df['su237'] > 0) & (df['se01d'] == 1)]
    # Compute average su237 over the filtered set
    avg_su237 = df_filtered['su237'].mean()
    # Keep households with su237 greater than the average
    df_filtered = df_filtered[df_filtered['su237'] > avg_su237]
    # Sort by su237 descending and take top 5
    result = df_filtered[['folio', 'su237', 'se01d']].sort_values('su237', ascending=False).head(5)
    return result