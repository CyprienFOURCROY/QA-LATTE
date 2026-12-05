import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Calculate average age
    avg_age = df_portad['edad'].mean()

    # Filter households with age > average age
    df_filtered = df_portad[df_portad['edad'] > avg_age]

    # Filter for households with non-missing TU CASA Y VIVIENDA RURAL (in01a3_1)
    # Note: The schema shows 'in01a3_1' and 'in01a3_2'. The metadata says 'in01a3_1' is for TU CASA Y VIVIENDA RURAL.
    # We assume 'in01a3_1' is the primary indicator. If it's missing, we exclude.
    df_filtered = df_filtered[df_filtered['in01a3_1'].notna()]

    # Merge with nna table to get nna02 (number non-ag business)
    df_merged = df_filtered.merge(df_nna, on='folio', how='inner')

    # Group by State ('ent') and TU CASA Y VIVIENDA RURAL ('in01a3_1')
    # Calculate average of nna02 for each group, ignoring missing values in nna02
    result = df_merged.groupby(['ent', 'in01a3_1'])['nna02'].mean().reset_index()
    result.columns = ['State', 'TU_CASA_VIVIENDA_RURAL', 'avg_nna02']

    # Sort by avg_nna02 descending and take top 5
    result = result.sort_values('avg_nna02', ascending=False).head(5)

    # Reorder columns to match expected output format if necessary, but the question asks for combinations and the average.
    # The question asks: "Which 5 combinations... have the highest average... For each, also give that average."
    # So the output should contain the combination keys and the average value.
    
    return result