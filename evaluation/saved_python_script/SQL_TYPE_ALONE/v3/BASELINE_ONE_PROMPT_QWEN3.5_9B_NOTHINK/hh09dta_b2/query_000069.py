import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # Column in ii_se is 'se01d'. Value 1 means Yes.
    mask_natural_disaster = df_se['se01d'] == 1.0
    df_se_filtered = df_se[mask_natural_disaster]

    # Get the unique folios from the filtered data
    folios_with_disaster = df_se_filtered['folio'].unique()

    # Filter the portad table to get the state for these households
    df_portad_filtered = df_portad[df_portad['folio'].isin(folios_with_disaster)]

    # Filter the crh table to get the debt values for these households
    df_crh_filtered = df_crh[df_crh['folio'].isin(folios_with_disaster)]

    # Merge portad (for state) and crh (for debt) on folio
    # We need to keep the state from portad and the debt from crh
    merged_df = df_portad_filtered.merge(df_crh_filtered, on='folio', how='inner')

    # Select the relevant columns: 'ent' (State) and 'crh04_2' (Value pesos total debts + interests)
    # 'ent' is float32 in the schema but represents integer codes. We can treat it as is or convert.
    # The question asks for "values of State", which are the codes (e.g., 20, 2, etc.).
    result_df = merged_df[['ent', 'crh04_2']]

    # Calculate the average of 'crh04_2' for each 'ent', ignoring missing values
    # dropna=True is default for mean, so it handles NaNs in 'crh04_2'
    averages = result_df.groupby('ent')['crh04_2'].mean().reset_index()
    averages.columns = ['ent', 'average_debt']

    # Sort by average_debt descending and take the top 10
    top_10 = averages.sort_values(by='average_debt', ascending=False).head(10)

    # Reorder columns to match the expected output format if necessary, but standard is fine.
    # The question asks for "Which 10 values of State... and that average".
    # So columns should be 'ent' and 'average_debt'.

    return top_10