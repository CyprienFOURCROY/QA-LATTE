import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 0)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh04'].isin([3, 4]))].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ah03a'] == 1) & (n6['ah04e_1'] == 1)].copy()
    n8 = n5.rename(columns={'ls': 'ii_portad.ls'}).merge(n7.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n10 = pd.DataFrame({'overall_avg_age': [n9['avg_age_per_hh'].mean()]})

    return n10