import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_in'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ah03d'] == 3.0) & (n5['in02a10'] > 0.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_individuals=('folio', 'count'))
    n9 = pd.DataFrame({'min_count': [n7['n_individuals'].min()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n8: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n8_scalar = n9['min_count'].item()
    n8 = n7[n7['n_individuals'] >= n8_scalar].copy()
    n10 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11