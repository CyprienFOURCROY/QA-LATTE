import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households where Individual ID is "01"
    df_portad_filtered = df_portad[df_portad['ls'] == '01']

    # Merge with ii_ah to get ownership of living house
    df_merged_ah = pd.merge(df_portad_filtered, df_ah, on=['folio', 'ls'], how='inner')
    df_ah_yes = df_merged_ah[df_merged_ah['ah03a'] == 1.0]

    # Merge with ii_crh to get credit/loans information
    df_merged_crh = pd.merge(df_ah_yes, df_crh, on='folio', how='inner')
    df_crh_value = df_merged_crh[df_merged_crh['crh02_1'] == 1.0]

    # Group by state and calculate average age and count
    result = df_crh_value.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()

    # Sort by average_age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    return result