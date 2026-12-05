import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_crh_enriched = tables["ii_crh_enriched"]

    # Step 1: Filter ii_ah for households owning a motor vehicle (ah03d = 1)
    df_ah_motor_vehicle = df_ah[df_ah['ah03d'] == 1].copy()

    # Step 2: Merge filtered ii_ah with ii_crh_enriched on folio and ls
    df_merged = pd.merge(
        df_ah_motor_vehicle,
        df_crh_enriched,
        on=['folio', 'ls'],
        how='inner'
    )

    # Step 3: Apply the second filter: "Last 12 months money owed credit/loans" is "Value" (crh02_1 = 1)
    df_filtered = df_merged[df_merged['crh02_1'] == 1].copy()

    # Step 4: Merge with ii_portad to get the State (ent)
    df_final = pd.merge(
        df_filtered,
        df_portad,
        on=['folio', 'ls'],
        how='inner'
    )

    # Step 5: Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2) grouped by State (ent)
    # We ignore missing values (NaNs) by default in .mean()
    avg_values = df_final.groupby('ent')['crh02_2'].mean().reset_index()
    avg_values.rename(columns={'crh02_2': 'average_crh02_2'}, inplace=True)

    # Step 6: Filter for averages greater than 5000
    avg_values_filtered = avg_values[avg_values['average_crh02_2'] > 5000]

    # Step 7: Sort and select the top 5
    result = avg_values_filtered.sort_values(by='average_crh02_2', ascending=False).head(5)

    return result