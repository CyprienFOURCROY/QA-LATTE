import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households that feel safe at home
    safe_folios = df_vlh[df_vlh["vlh04"].isin([1, 2])][["folio"]].drop_duplicates()

    # Get state for each household
    safe_folios = safe_folios.merge(df_portad[["folio", "ent"]], on="folio", how="left")

    # Compute first non‑null electronic device value per household
    device_series = df_ah.groupby("folio")["ah04e_2"].apply(
        lambda s: s.dropna().iloc[0] if not s.dropna().empty else np.nan
    )
    device_df = device_series.reset_index().rename(columns={"ah04e_2": "device_value"})

    # Merge with safe households
    merged = safe_folios.merge(device_df, on="folio", how="left")

    # Average per state, ignore NaNs
    result = (
        merged.groupby("ent")["device_value"]
        .mean()
        .reset_index()
        .rename(columns={"ent": "State", "device_value": "average_value_electronic_device"})
        .sort_values("average_value_electronic_device", ascending=False)
        .head(10)
    )

    return result