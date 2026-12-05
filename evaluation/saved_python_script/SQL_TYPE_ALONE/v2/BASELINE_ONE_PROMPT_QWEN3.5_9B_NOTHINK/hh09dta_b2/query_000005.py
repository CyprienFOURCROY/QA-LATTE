import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Step 1: Filter households where "Number of times robbed in HH since 2005" (vlh13a) >= 1
    # Note: The question asks to consider households with this condition.
    # However, the subsequent filtering is based on "all these households" (the ones from step 1).
    # Let's identify the subset of households (folios) that meet the initial condition.
    initial_subset = df_vlh[df_vlh["vlh13a"] >= 1]
    initial_folios = set(initial_subset["folio"])

    # Step 2: Compute the average of "Number of times robbed in HH since 2005" (vlh13a)
    # over "all these households" (the initial subset).
    avg_robbed_since_2005 = initial_subset["vlh13a"].mean()

    # Step 3: Filter the initial subset further:
    # a) "Number of times robbed in HH since 2005" > avg_robbed_since_2005
    # b) "Last 12 months HHM produce/sell egg" (inr02d) is "Yes" (1)
    # We need to join with df_inr to check inr02d.
    
    # Join vlh and inr on folio
    merged_df = df_vlh.merge(df_inr, on="folio", how="inner")
    
    # Apply filters
    # Filter 1: folio must be in initial_folios (already implied by vlh13a >= 1 check if we start from there, 
    # but merging might drop some if inr is missing, though schema implies 1:1 or similar. 
    # Let's stick to the logic: Start with vlh where vlh13a >= 1, then merge, then filter).
    
    # Actually, the prompt says "Consider the households whose ... is at least 1". 
    # Then "computed over all these households". 
    # Then filter "whose ... is greater than the average ... and whose ... is Yes".
    
    # Let's construct the dataframe for the final calculation directly.
    # 1. Start with df_vlh where vlh13a >= 1
    # 2. Merge with df_inr to get inr02d
    # 3. Filter where inr02d == 1
    # 4. Filter where vlh13a > avg_robbed_since_2005 (calculated in step 2)
    
    # Re-calculate avg_robbed_since_2005 strictly on the set of households with vlh13a >= 1
    # Even if they don't have inr data, they are part of the "all these households" for the average calculation.
    # But for the final filter, we need both conditions.
    
    # Let's get the list of folios with vlh13a >= 1
    folios_with_robbery = df_vlh[df_vlh["vlh13a"] >= 1]["folio"].unique()
    
    # Calculate average on this set
    robbery_values = df_vlh[df_vlh["vlh13a"] >= 1]["vlh13a"]
    avg_val = robbery_values.mean()
    
    # Now filter for the final answer:
    # 1. folio in folios_with_robbery
    # 2. vlh13a > avg_val
    # 3. inr02d == 1
    
    # Merge to get inr02d
    temp_df = df_vlh[df_vlh["folio"].isin(folios_with_robbery)].merge(
        df_inr, on="folio", how="inner"
    )
    
    # Filter conditions
    final_df = temp_df[
        (temp_df["vlh13a"] > avg_val) & 
        (temp_df["inr02d"] == 1)
    ]
    
    # Calculate average "Value wash machine/stove" (ah04f_2)
    # Missing values count as 0.
    # ah04f_2 is in df_ah. We need to merge final_df with df_ah.
    
    result_df = final_df.merge(df_ah, on="folio", how="inner")
    
    # Extract the column, replace NaN with 0, and compute mean
    values = result_df["ah04f_2"].fillna(0)
    average_value = values.mean()
    
    return pd.DataFrame({"average_value_wash_machine_stove": [average_value]})