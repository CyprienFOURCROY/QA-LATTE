import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households where "Borrowed helped HH events" is "Borrowed"
    # Based on metadata: se05_1a means "Borrowed helped HH events", value 1 is "Borrowed"
    mask_borrowed = df_se["se05_1a"] == 1.0
    df_filtered = df_se[mask_borrowed].copy()

    # Merge with other tables on 'folio'
    df_merged = df_filtered.merge(df_crh, on="folio", how="inner")
    df_merged = df_merged.merge(df_in, on="folio", how="inner")

    # Select relevant columns
    # "Last 12 months amount received life insurance?" -> in01f_2 (value in pesos)
    # "Value money paid in pesos last 12 months" -> crh03_2
    df_result = df_merged[["in01f_2", "crh03_2"]]

    # Drop rows where "Last 12 months amount received life insurance?" is missing
    df_result = df_result.dropna(subset=["in01f_2"])

    # Group by the life insurance amount and count households
    counts = df_result.groupby("in01f_2").size().reset_index(name="count")

    # Sort by count descending and take top 10
    top_10 = counts.nlargest(10, "count")

    # For each household in the top 10, calculate:
    # 1. Number of households with recorded "Value money paid in pesos last 12 months" (crh03_2 not null)
    # 2. Average "Value money paid in pesos last 12 months" (ignoring missing values)
    
    result_list = []
    for _, row in top_10.iterrows():
        insurance_val = row["in01f_2"]
        count_total = row["count"]
        
        # Filter for this specific insurance value
        subset = df_result[df_result["in01f_2"] == insurance_val]
        
        # Count non-null crh03_2
        count_paid = subset["crh03_2"].notna().sum()
        
        # Average crh03_2 ignoring missing values
        avg_paid = subset["crh03_2"].mean()
        
        result_list.append({
            "insurance_amount": insurance_val,
            "household_count": count_total,
            "households_with_paid": count_paid,
            "average_paid": avg_paid
        })

    result_df = pd.DataFrame(result_list)
    return result_df