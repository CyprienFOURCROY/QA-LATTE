import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where Age Interviewed > 30
    df_portad_filtered = df_portad[df_portad['edad'] > 30]

    # Merge with ii_crh to get savings information
    df_crh_filtered = df_crh[df_crh['crh01_1b'] == 2.0]  # Bank savings

    # Merge with ii_inr to get dairy food production information
    df_inr_filtered = df_inr[df_inr['inr02a'] == 1.0]  # Dairy food production

    # Merge all three dataframes
    merged_df = df_portad_filtered.merge(df_crh_filtered, on='folio', how='inner')
    merged_df = merged_df.merge(df_inr_filtered, on='folio', how='inner')

    # Sort by age in descending order and take top 10
    result_df = merged_df.sort_values('edad', ascending=False).head(10)

    # Select all columns from all tables
    result_df = result_df[['edad', 'ent', 'folio', 'ls_x', 'rel', 'inr02a', 'inr02b', 'inr02c', 'inr02d', 'inr02e', 'inr02f', 'inr02g', 'inr02h', 'inr02i', 'inr02j', 'inr02k', 'inr03a', 'inr03b', 'inr03c', 'inr03d', 'inr03e', 'inr03f', 'inr03g', 'inr03h', 'inr03i', 'inr03j', 'inr03k', 'inr04a', 'inr04b', 'inr04c', 'inr04d', 'inr04e', 'inr04f', 'inr04g', 'inr04h', 'inr04i', 'inr04j', 'inr04k', 'inr05a_1', 'inr05b_1', 'inr05c_1', 'inr05d_1', 'inr05e_1', 'inr05f_1', 'inr05g_1', 'inr05h_1', 'inr05i_1', 'inr05j_1', 'inr05k_1', 'ls_y', 'crh01_1a', 'crh01_1b', 'crh01_1c', 'crh01_1d', 'crh01_1e', 'crh01_1f', 'crh01_1g', 'crh01_1h', 'crh01_1i', 'crh01_1j', 'crh01_1k', 'crh02_1', 'crh02_2', 'crh02a', 'crh02b', 'crh02c', 'crh02d', 'crh03_1', 'crh03_2', 'crh03a', 'crh03b', 'crh03c', 'crh03d', 'crh04_1', 'crh04_2', 'crh04a', 'crh04b', 'crh04c', 'crh04d']]

    # Rename ls columns to avoid conflict
    result_df = result_df.rename(columns={'ls_x': 'ls_portad', 'ls_y': 'ls_inr'})

    return result_df