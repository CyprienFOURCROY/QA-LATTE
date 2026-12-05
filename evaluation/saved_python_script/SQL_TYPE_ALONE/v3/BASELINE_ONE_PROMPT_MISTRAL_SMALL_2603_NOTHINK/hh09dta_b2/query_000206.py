import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Step 1: Find states where at least one household received Pronjag
    pronjag_states = df_in[df_in["in03b"] == 1.0]["folio"].unique()

    # Step 2: Filter households in those states
    portad_pronjag = df_portad[df_portad["folio"].isin(pronjag_states)]

    # Step 3: Find households that own a motor car (ah03d1 == 1)
    motor_car_households = df_ah[df_ah["ah03d1"] == 1.0]["folio"].unique()

    # Step 4: Filter households that own a motor car and are in pronjag states
    filtered_households = portad_pronjag[portad_pronjag["folio"].isin(motor_car_households)]

    # Step 5: Group by state and calculate average age
    result = filtered_households.groupby("ent")["edad"].mean().reset_index()

    # Step 6: Get top 3 states by average age
    result = result.nlargest(3, "edad")

    return result