import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Calculate average age for households where HHM owns motor vehicle is "No" (ah03d == 3)
    avg_age_no_motor = df_portad[df_portad['folio'].isin(
        df_ah[df_ah['ah03d'] == 3]['folio']
    )]['edad'].mean()

    # Filter households where:
    # 1. HHM owns motor vehicle is "Yes" (ah03d == 1)
    # 2. Last 12 months money owed credit/loans is "Value" (crh02_1 == 1)
    # 3. Age Interviewed > average age of households where HHM owns motor vehicle is "No"
    motor_yes_folios = df_ah[df_ah['ah03d'] == 1]['folio']
    crh_filtered = df_ah[df_ah['folio'].isin(motor_yes_folios) & (df_ah['crh02_1'] == 1)]['folio']

    result_folios = df_portad[
        (df_portad['folio'].isin(crh_filtered)) &
        (df_portad['edad'] > avg_age_no_motor)
    ]['folio'].unique()

    # Count the number of unique households
    result_count = len(result_folios)

    return pd.DataFrame({"total_households": [result_count]})