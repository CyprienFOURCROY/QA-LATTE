import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_su'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ah03e'] == 1.0) & (n7['se01d'] == 3.0) & (n7['su022'] > 0.0)].copy()
    n9 = pd.DataFrame({'avg_nna02_renters': [n8['nna02'].mean()], 'count_renters_with_data': [n8['nna02'].count()]})
    n10 = tables['ii_nna'].copy()
    n11 = pd.DataFrame({'global_avg_nna02': [n10['nna02'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['global_avg_nna02'].item()
    n12 = n9[n9['avg_nna02_renters'] > n12_scalar].copy()
    n13 = n12[['avg_nna02_renters', 'count_renters_with_data']].copy()

    return n13