import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = pd.DataFrame({'overall_avg_edad': [n1['edad'].mean()]})
    n5 = n2[(n2['ah03n'] == 1)].copy()
    n6 = n3[(n3['vlh10a'] == 1)].copy()
    n7 = n5[n5['folio'].isin(n6['folio'])].copy()
    n8 = n1[n1['folio'].isin(n7['folio'])].copy()
    if len(n4) != 1:
        raise ValueError('scalar_filter n9: scalar branch n4 must return exactly one row, got ' + str(len(n4)))
    n9_scalar = n4['overall_avg_edad'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_edad_above_global=('edad', 'mean'), n_households=('folio', 'count'))
    n11 = n10.sort_values('avg_edad_above_global', ascending=False, kind='stable')

    return n11