import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = tables['ii_crh'].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['nna01'] == 1) & (n9['su01'] == 1) & (n9['crh03_1'].isin([1, 2, 3]))].copy()
    n11 = n10.groupby(['vlh01n'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), n_with_paid_value=('crh03_2', 'count'), avg_paid_value=('crh03_2', 'mean'))
    n12 = n11.sort_values('n_households', ascending=True, kind='stable')

    return n12