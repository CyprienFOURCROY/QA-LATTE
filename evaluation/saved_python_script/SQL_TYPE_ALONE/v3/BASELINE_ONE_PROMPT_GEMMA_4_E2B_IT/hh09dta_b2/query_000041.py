import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh_enriched = tables["ii_crh_enriched"]

    # Step 1: Filter ii_ah for households owning a motor vehicle ("Yes" = 1)
    df_ah_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # Step 2: Filter ii_crh_enriched for households with "Value" owed credit/loans ("Value" = 1)
    df_crh_value_debt = df_crh_enriched[df_crh_enriched['crh02_1'] == 1]

    # Step 3: Join the filtered datasets
    # Join ii_portad (for age and state) with the filtered AH data
    merged_df = pd.merge(df_portad, df_ah_motor_vehicle, on=['folio', 'ls'])

    # Join the result with the filtered CRH data
    merged_df = pd.merge(merged_df, df_crh_value_debt, on=['folio', 'ls'])

    # Step 4: Filter for households where Age Interviewed is greater than 30
    filtered_df = merged_df[merged_df['edad'] > 30]

    # Step 5: Group by State ('ent') and calculate the average 'edad'
    average_age_by_state = filtered_df.groupby('ent')['edad'].mean()

    # Step 6: Filter for states where the average Age Interviewed is greater than 30
    final_result = average_age_by_state[average_age_by_state > 30]

    return pd.DataFrame(final_result).reset_index()