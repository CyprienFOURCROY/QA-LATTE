import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 40)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_in'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[(n6['vlh04'] == 3)].copy()
    n8 = n7.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(household_income=('in02a10', 'max'))
    n9 = n8[(n8['household_income'] > 0)].copy()
    n10 = pd.DataFrame({'avg_income_recipients': [n9['household_income'].mean()]})

    return n10