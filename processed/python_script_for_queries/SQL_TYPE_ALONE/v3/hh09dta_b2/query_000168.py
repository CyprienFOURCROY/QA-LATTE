import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['vlh04'].isin([1.0, 2.0])) & (n5['inr02a'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_hh_safe_dairy=('folio', 'count'), avg_interviewee_age=('edad', 'mean'))
    n8 = n7.sort_values('n_hh_safe_dairy', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9