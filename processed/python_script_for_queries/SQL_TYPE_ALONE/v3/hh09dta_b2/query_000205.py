import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_age_per_hh=('edad', 'mean'))
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_1'] == 1)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6[['avg_age_per_hh']].copy()
    n8 = pd.DataFrame({'overall_mean_age_debt_ox': [n7['avg_age_per_hh'].mean()]})

    return n8