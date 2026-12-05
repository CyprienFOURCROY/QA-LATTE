import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20.0) & (n5['edad'] >= 40.0) & (n5['inr02a'] == 1.0) & (n5['su01'] == 1.0)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_hh_age=('edad', 'mean'), avg_fertilizer_expense=('su231', 'mean'), n_persons=('ent', 'count'))
    n8 = pd.DataFrame({'total_qualified_households': [n7['folio'].count()], 'overall_avg_age': [n7['avg_hh_age'].mean()], 'overall_avg_fertilizer_expense': [n7['avg_fertilizer_expense'].mean()]})

    return n8