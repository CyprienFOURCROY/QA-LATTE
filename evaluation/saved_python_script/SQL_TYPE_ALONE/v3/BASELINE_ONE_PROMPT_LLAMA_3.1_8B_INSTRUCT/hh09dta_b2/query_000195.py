import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Calculate average age
    avg_age = df_portad["edad"].mean()

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Filter households that lost viv/neg natural disaster
    lost_households = df_se[df_se["se01d"] == 1]

    # Filter households with age greater than average age
    older_households = oaxaca_households[oaxaca_households["edad"] > avg_age]

    # Filter households that own motor vehicle
    motor_vehicle_households = df_ah[df_ah["ah03d"] == 1]

    # Merge all filters
    result = older_households.merge(lost_households, on="folio").merge(motor_vehicle_households, on="folio")

    # Return the count of households
    return pd.DataFrame({"count": [result.shape[0]]})