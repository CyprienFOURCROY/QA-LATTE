import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_se'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['su01'] == 1) & (n5['se01d'] == 1)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), num_individuals=('ls', 'count'))
    n8 = pd.DataFrame({'overall_avg_age': [n6['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['overall_avg_age'].item()
    n9 = n7[n7['avg_age'] > n9_scalar].copy()
    n10 = n9.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10[['ent', 'avg_age', 'num_individuals']].copy()

    return n11