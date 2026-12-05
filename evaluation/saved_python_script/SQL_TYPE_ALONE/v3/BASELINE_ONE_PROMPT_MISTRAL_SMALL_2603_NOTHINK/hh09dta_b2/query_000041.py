import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    owns_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Filter for households with "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    has_credit_loan = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge the two filtered dataframes on folio and ls
    merged = pd.merge(owns_motor_vehicle, has_credit_loan, on=['folio', 'ls'])

    # Merge with portad to get age and state information
    merged = pd.merge(merged, df_portad, on=['folio', 'ls'])

    # Group by state and calculate average age
    result = merged.groupby('ent')['edad'].mean().reset_index()

    # Filter states with average age > 30
    result = result[result['edad'] > 30]

    # Rename columns for clarity
    result.columns = ['State', 'Average_Age_Interviewed']

    return result