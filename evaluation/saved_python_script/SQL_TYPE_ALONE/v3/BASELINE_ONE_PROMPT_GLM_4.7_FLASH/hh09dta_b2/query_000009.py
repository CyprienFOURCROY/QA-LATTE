import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    portad = tables["ii_portad"]
    nna = tables["ii_nna"]

    # Filter for Oaxaca (ent == 20) and HHM owns non-ag business (nna01 == 1)
    # Based on the metadata, Oaxaca is 20.0 and "Yes" is 1.0
    portad_filtered = portad[portad['ent'] == 20.0]
    nna_filtered = nna[nna['nna01'] == 1.0]

    # Merge the tables on folio to link household data with business data
    merged = pd.merge(portad_filtered, nna_filtered, on='folio', how='inner')

    # Group by State (ent) and calculate the mean of Age (edad)
    result = merged.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['ent', 'average_age']

    # Sort by average age in descending order
    result = result.sort_values(by='average_age', ascending=False)

    return result