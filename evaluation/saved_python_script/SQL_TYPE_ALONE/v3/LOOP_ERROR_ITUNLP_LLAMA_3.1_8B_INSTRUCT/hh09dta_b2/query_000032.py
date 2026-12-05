import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Merge tables on "folio"
    merged_table = pd.merge(df_portad, df_su, on="folio")
    merged_table = pd.merge(merged_table, df_crh, on="folio")

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = merged_table[merged_table["ent"] == 20]

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    yes_plot_households = oaxaca_households[oaxaca_households["su01"] == 1]

    # Filter households whose "Which type of institution HHM have savings: Bank" is "Bank"
    bank_households = yes_plot_households[yes_plot_households["crh01_1b"] == 2]

    # Compute average "Age Interviewed" for these households
    avg_age = bank_households["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    older_households = bank_households[bank_households["edad"] > avg_age]

    # Select required columns
    result = older_households[["folio", "edad", "ent", "su01", "crh01_1b"]]

    return result