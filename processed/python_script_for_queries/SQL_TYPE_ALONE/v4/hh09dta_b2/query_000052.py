import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = tables['ii_crh'].copy()
    n4 = tables['ii_in'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['se05_1a'] == 1.0)].copy()
    n9 = n8.groupby(['in01f_1'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), n_reported_payments=('crh03_2', 'count'), avg_payment=('crh03_2', 'mean'))
    n10 = n9[['in01f_1', 'n_households', 'n_reported_payments', 'avg_payment']].copy()
    n11 = n10.sort_values('n_households', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12