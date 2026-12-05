import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_hh=('edad', 'mean'))
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01a'] == 1.0)].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[(n5['crh02_1'].isin([1.0, 2.0]))].copy()
    n7 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['crh02_1'], as_index=False, dropna=True, sort=True).agg(mean_avg_edad_by_debt=('avg_edad_hh', 'mean'))

    return n9