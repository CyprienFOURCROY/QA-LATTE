import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Step 1: Identify households where "HHM owns motor vehicle?" is "Yes"
    # Column: ah03d
    households_with_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]['folio'].unique()

    # Step 2: Compute the average "Age Interviewed" for these households
    # Join portad with ah to get age for these households
    df_portad_mv = df_portad[df_portad['folio'].isin(households_with_motor_vehicle)]
    avg_age_mv = df_portad_mv['edad'].mean()

    # Step 3: Identify households where "HHM owns living house?" is "Yes"
    # Column: ah03a
    households_with_living_house = df_ah[df_ah['ah03a'] == 1.0]['folio'].unique()

    # Step 4: Filter these households by Age > avg_age_mv
    df_portad_lh = df_portad[df_portad['folio'].isin(households_with_living_house)]
    df_filtered = df_portad_lh[df_portad_lh['edad'] > avg_age_mv]

    # Step 5: Sort by 'edad' descending and take top 10
    df_top10 = df_filtered.sort_values(by='edad', ascending=False).head(10)

    # Step 6: Select folio and edad, reset index
    result = df_top10[['folio', 'edad']].reset_index(drop=True)

    return result