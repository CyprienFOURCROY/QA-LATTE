import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh10b'] == 1)].copy()
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se05_1i'] == 9)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh04_1'] == 1)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = tables['ii_crh'].copy()
    n10 = n9[(n9['crh04_1'] == 1)].copy()
    n11 = pd.DataFrame({'global_avg_debt': [n10['crh04_2'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['global_avg_debt'].item()
    n12 = n8[n8['crh04_2'] > n12_scalar].copy()
    n13 = n12[['folio', 'vlh10b', 'se05_1i', 'crh04_2']].copy()
    n14 = n13.groupby(['vlh10b', 'se05_1i'], as_index=False, dropna=True, sort=True).agg(mean_total_debt=('crh04_2', 'mean'), household_count=('folio', 'count'))

    return n14