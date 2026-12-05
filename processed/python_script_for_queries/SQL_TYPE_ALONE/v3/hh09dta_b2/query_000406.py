import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_individuals=('ls', 'count'), avg_age=('edad', 'mean'))
    n3 = n2[(n2['n_individuals'] >= 50)].copy()
    n4 = pd.DataFrame({'global_avg_age': [n1['edad'].mean()]})
    if len(n4) != 1:
        raise ValueError('scalar_filter n5: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n5_scalar = n4['global_avg_age'].item()
    n5 = n3[n3['avg_age'] > n5_scalar].copy()
    n6 = n5[['ent', 'avg_age', 'n_individuals']].copy()
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')

    return n7