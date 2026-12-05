import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter for Oaxaca (ent == 20)
    # Note: The sample shows 'ent' as 20.0, so we compare with float 20.0
    oaxaca_df = df_portad[df_portad['ent'] == 20.0]

    # Filter for "Last 5 years HH: lost viv/neg natural disaster" == Yes (1)
    # The column is 'se02da_1' based on schema and metadata
    disaster_df = oaxaca_df.merge(
        df_se[['folio', 'se02da_1']], 
        on='folio', 
        how='inner'
    )
    disaster_df = disaster_df[disaster_df['se02da_1'] == 1.0]

    # Calculate average age over these filtered households
    avg_age = disaster_df['edad'].mean()

    # Filter for Age > average age
    result_df = disaster_df[disaster_df['edad'] > avg_age]

    # Merge with non-ag business data (nna01)
    # nna01: 1 = Yes, 2 = No
    final_df = result_df.merge(
        df_nna[['folio', 'nna01']], 
        on='folio', 
        how='inner'
    )

    # Select required columns
    # "Household ID" -> folio
    # "Age Interviewed" -> edad
    # "Last 5 years HH: lost viv/neg natural disaster" -> se02da_1
    # "HHM owns/shares non-ag business" -> nna01
    output_df = final_df[['folio', 'edad', 'se02da_1', 'nna01']]

    return output_df