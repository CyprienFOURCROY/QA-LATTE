import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter households with "Last 12 months money owed credit/loans" as "Value"
    crh_filtered = df_crh[df_crh["crh02_1"] == 1]
    
    # Filter households with "Last 5 years HH: disease/accident/hospital HHM?" as "Yes"
    se_filtered = df_se[df_se["se01b"] == 1]
    
    # Merge filtered DataFrames on 'folio'
    merged_df = pd.merge(crh_filtered, se_filtered, on="folio")
    
    # Get unique household IDs from the merged DataFrame
    unique_households = merged_df["folio"].unique()
    
    # Filter portad DataFrame for these households
    portad_filtered = df_portad[df_portad["folio"].isin(unique_households)]
    
    # Calculate the average age
    avg_age = portad_filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})