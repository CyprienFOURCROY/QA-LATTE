import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02a'] == 1.0) & (n5['se01e'] == 3.0) & (n5['ent'] == 20.0)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n8 = pd.DataFrame({'overall_avg': [n7['avg_edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['overall_avg'].item()
    n9 = n7[n7['avg_edad'] > n9_scalar].copy()
    n10 = n9.sort_values('avg_edad', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11