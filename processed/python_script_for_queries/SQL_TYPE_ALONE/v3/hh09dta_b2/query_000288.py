import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_mean_edad=('edad', 'mean'))
    n4 = tables['ii_ah'].copy()
    n5 = n4[(n4['ah03d'] == 1.0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_vlh'].copy()
    n8 = n7[(n7['vlh04'].isin([3.0, 4.0]))].copy()
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = pd.DataFrame({'overall_avg_age': [n9['hh_mean_edad'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['overall_avg_age'].item()
    n11 = n9[n9['hh_mean_edad'] > n11_scalar].copy()
    n12 = n11[['folio', 'hh_mean_edad']].copy()

    return n12