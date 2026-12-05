import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] >= 18)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(adult_count=('edad', 'count'))
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in02a10'] > 0)].copy()
    n6 = n5[n5['folio'].isin(n3['folio'])].copy()
    n7 = tables['ii_in'].copy()
    n8 = n7[(n7['in03a'] == 3)].copy()
    n9 = n8[n8['folio'].isin(n3['folio'])].copy()
    n10 = n9[(n9['in02a10'] > 0)].copy()
    n11 = pd.DataFrame({'avg_other_prog_nonliconsa_adult': [n10['in02a10'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['avg_other_prog_nonliconsa_adult'].item()
    n12 = n6[n6['in02a10'] > n12_scalar].copy()
    n13 = n12[['folio', 'in02a10']].copy()
    n14 = n13.sort_values('in02a10', ascending=False, kind='stable')
    n15 = n14.head(10)

    return n15