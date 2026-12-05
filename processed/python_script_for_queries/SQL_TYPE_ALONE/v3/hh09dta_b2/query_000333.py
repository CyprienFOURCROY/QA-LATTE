import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['inr02a'] == 1) & (n5['crh02_1'] == 1)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_hh=('edad', 'mean'))
    n8 = pd.DataFrame({'overall_avg_age': [n7['avg_age_hh'].mean()]})

    return n8