import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01b'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_in'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_gov_income=('in02a10', 'mean'))
    n8 = n7[(n7['avg_gov_income'] > 1000.0)].copy()

    return n8