import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['nna01'] == 1) & (n5['crh02_1'] == 1)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_hh_age=('edad', 'mean'))
    n8 = n1[(n1['ent'] == 20)].copy()
    n9 = pd.DataFrame({'overall_oax_age': [n8['edad'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['overall_oax_age'].item()
    n10 = n7[n7['avg_hh_age'] > n10_scalar].copy()
    n11 = n10.sort_values('avg_hh_age', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12