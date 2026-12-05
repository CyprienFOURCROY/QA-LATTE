import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['inr02a'] == 1) & (n5['se01c'] == 1)].copy()
    n7 = pd.DataFrame({'avg_age': [n6['edad'].mean()], 'total_households': [n6['folio'].count()], 'borrowed_count': [n6['se05_1a'].count()]})
    n8 = n7[['avg_age', 'total_households', 'borrowed_count']].copy()

    return n8