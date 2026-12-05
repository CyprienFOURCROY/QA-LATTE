import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_household=('edad', 'mean'))
    n4 = tables['ii_vlh'].copy()
    n5 = n4[(n4['vlh04'].isin([1.0, 2.0]))].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_nna'].copy()
    n8 = n7[(n7['nna01'] == 2.0)].copy()
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = pd.DataFrame({'overall_mean_age': [n9['avg_age_per_household'].mean()]})

    return n11