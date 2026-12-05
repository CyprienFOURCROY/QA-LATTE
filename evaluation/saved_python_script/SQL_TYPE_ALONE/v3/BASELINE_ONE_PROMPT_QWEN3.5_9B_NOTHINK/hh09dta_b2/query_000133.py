import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Filter for Individual ID '01'
    df_portad = df_portad[df_portad['ls'] == '01']
    
    # Filter for "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # Based on schema, this corresponds to se02da_1 (Yes=1)
    df_se = df_se[df_se['se02da_1'] == 1]
    
    # Filter for "HHM owns/shares non-ag business" is "Yes"
    # Based on schema, this corresponds to nna01 (Yes=1)
    df_nna = df_nna[df_nna['nna01'] == 1]
    
    # Merge the tables on 'folio'
    df_merged = df_portad.merge(df_se, on='folio', how='inner')
    df_merged = df_merged.merge(df_nna, on='folio', how='inner')
    
    # Map 'ent' (State) to names for clarity, though we just need counts and averages
    # The question asks for the values of "State". We will use the numeric codes as they appear in the data
    # or map them if needed. The sample shows 'ent' as 20.0. The metadata lists codes.
    # We will group by the 'ent' column directly.
    
    # Group by State ('ent')
    grouped = df_merged.groupby('ent').agg(
        count=('folio', 'count'),
        avg_age=('edad', 'mean')
    ).reset_index()
    
    # Sort by count descending and take top 5
    result = grouped.sort_values(by='count', ascending=False).head(5)
    
    # Rename columns to match expected output format if necessary, but standard is fine
    # The question asks: "Which 5 values of 'State' ... have the highest number ... For each, also give that number, and the average 'Age Interviewed'"
    
    return result