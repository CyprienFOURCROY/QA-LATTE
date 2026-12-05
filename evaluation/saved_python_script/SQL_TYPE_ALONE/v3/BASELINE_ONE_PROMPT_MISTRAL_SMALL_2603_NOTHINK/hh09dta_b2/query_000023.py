import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Compute average age in Oaxaca
    avg_age_oaxaca = oaxaca_households['edad'].mean()

    # Filter households where HHM owns/shares non-ag business is Yes (1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get age and state
    merged_nna = pd.merge(nna_yes, df_portad, on='folio', how='inner')

    # Filter households where Last 12 months money owed credit/loans is Value (1)
    crh_value = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with previous result
    merged_crh = pd.merge(merged_nna, crh_value, on='folio', how='inner')

    # Filter households where state is Oaxaca (20.0)
    oaxaca_filtered = merged_crh[merged_crh['ent'] == 20.0]

    # Compute average age for these filtered households
    avg_age_filtered = oaxaca_filtered['edad'].mean()

    # Get households with age > average age of filtered households
    high_age_households = oaxaca_filtered[oaxaca_filtered['edad'] > avg_age_filtered]

    # Sort by age descending and take top 5
    top5 = high_age_households.sort_values('edad', ascending=False).head(5)

    # Select relevant columns and rename for output
    result = top5[['folio', 'edad']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed'})

    return result