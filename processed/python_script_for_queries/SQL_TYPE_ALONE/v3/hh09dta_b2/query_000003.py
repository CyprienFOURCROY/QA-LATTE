import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['nna01'] == 1) & (n5['inr02a'] == 1)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'))
    n8 = pd.DataFrame({'global_avg_age': [n6['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['global_avg_age'].item()
    n9 = n7[n7['avg_age'] > n9_scalar].copy()
    n10 = n9[['ent', 'avg_age']].copy()
    n11 = n10.sort_values('avg_age', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12