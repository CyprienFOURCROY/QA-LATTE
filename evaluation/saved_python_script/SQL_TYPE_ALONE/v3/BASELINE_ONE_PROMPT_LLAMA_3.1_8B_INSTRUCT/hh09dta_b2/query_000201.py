import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Filter households that own non-ag business
    df_owned_business = df_nna[df_nna["nna01"] == 1]

    # Merge with su table to get total plots/pieces of land
    df_owned_business = pd.merge(df_owned_business, df_su, on="folio")

    # Filter households with total plots/pieces of land greater than 0.5
    df_owned_business = df_owned_business[df_owned_business["su03"] > 0.5]

    # Sort by total plots/pieces of land in descending order
    df_owned_business = df_owned_business.sort_values(by="su03", ascending=False)

    return df_owned_business[["folio", "su03"]]