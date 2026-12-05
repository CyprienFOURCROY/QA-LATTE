import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_member_rows=('folio', 'count'))
    n4 = tables['ii_inr'].copy()
    n5 = n4[(n4['inr02a'] == 1.0)].copy()
    n6 = n5.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(dairy_rows=('inr02a', 'count'))
    n7 = n3[n3['folio'].isin(n6['folio'])].copy()
    n8 = tables['ii_crh'].copy()
    n9 = n8[(n8['crh02_1'] == 1.0)].copy()
    n10 = n7.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_amount=('crh04_2', 'mean'))
    n12 = pd.DataFrame({'overall_avg_debt_amount': [n10['crh04_2'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['overall_avg_debt_amount'].item()
    n13 = n11[n11['avg_debt_amount'] > n13_scalar].copy()
    n14 = n13.sort_values('avg_debt_amount', ascending=False, kind='stable')
    n15 = n14.head(5)

    return n15