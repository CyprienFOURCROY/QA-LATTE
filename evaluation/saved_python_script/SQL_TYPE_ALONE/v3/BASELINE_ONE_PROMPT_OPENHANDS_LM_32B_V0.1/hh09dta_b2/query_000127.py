import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the relevant tables
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households that own/share non-ag business
    nna_yes = df_nna[df_nna["nna01"] == 1.0]

    # Calculate the average total debts + interests for households that own/share non-ag business
    avg_debts = nna_yes.merge(df_crh, on="folio").dropna(subset=["crh04_2"])["crh04_2"].mean()

    # Filter households that produce/sell meat and have total debts + interests greater than the average
    result = (
        df_inr[df_inr["inr02c"] == 1.0]
        .merge(df_crh, on="folio")
        .dropna(subset=["crh04_2"])
        .query("crh04_2 > @avg_debts")
        [["folio", "crh04_2"]]
    )

    return result