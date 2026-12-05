import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    
    # Filter households where "HHM owns/shares non-ag business" (nna01) is Yes (1)
    # and "# Total plots/pieces of land" (su03) is greater than 0.5
    # Note: su03 is a float column, so we compare directly.
    filtered_df = df_nna.merge(
        df_su, 
        on='folio', 
        how='inner'
    ).query('nna01 == 1 & su03 > 0.5')
    
    # Select only the required column and sort by it descending
    result_df = filtered_df[['su03']].sort_values(by='su03', ascending=False)
    
    return result_df