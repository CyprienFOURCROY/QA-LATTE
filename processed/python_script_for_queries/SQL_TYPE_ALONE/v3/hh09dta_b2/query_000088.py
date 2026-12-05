import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent', 'edad']].copy()
    n3 = n2[(n2['edad'] >= 25.0)].copy()
    n4 = tables['ii_ah'].copy()
    n5 = n4[['folio', 'ah03d']].copy()
    n6 = n5[(n5['ah03d'] == 1.0)].copy()
    n7 = n3.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_crh'].copy()
    n9 = n8[(n8['crh02_1'] == 1.0)].copy()
    n10 = n9[['folio', 'crh02_2']].copy()
    n11 = n7.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_amount=('crh02_2', 'mean'), household_count=('folio', 'count'))
    n13 = n12.sort_values('avg_debt_amount', ascending=False, kind='stable')
    n14 = n13.head(5)

    return n14