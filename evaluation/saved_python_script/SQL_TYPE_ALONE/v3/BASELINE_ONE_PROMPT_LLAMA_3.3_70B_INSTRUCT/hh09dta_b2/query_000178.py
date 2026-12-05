import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    # Filter households whose "Entered force rob in HH: Yes, into the dwelling you currently live in" is "Yes, into the dwelling you currently live in"
    df_vlh_filtered = df_vlh[df_vlh["vlh12a"] == 1.0]

    # Merge df_portad and df_vlh_filtered on "folio"
    df_portad_vlh = pd.merge(df_portad, df_vlh_filtered[["folio"]], on="folio")

    # Filter households whose "Borrowed helped HH events" is "Borrowed"
    df_su_filtered = df_su[df_su["se05_1a"] == 1.0]

    # Merge df_portad_vlh and df_su_filtered on "folio"
    df_portad_vlh_su = pd.merge(df_portad_vlh, df_su_filtered[["folio"]], on="folio")

    # Group by "State" and calculate average "Age Interviewed"
    df_avg_age = df_portad_vlh_su.groupby("ent")["edad"].mean().reset_index()

    # Calculate overall average "Age Interviewed"
    overall_avg_age = df_portad_vlh_su["edad"].mean()

    # Filter states with average "Age Interviewed" greater than overall average
    df_avg_age_filtered = df_avg_age[df_avg_age["edad"] > overall_avg_age]

    return df_avg_age_filtered