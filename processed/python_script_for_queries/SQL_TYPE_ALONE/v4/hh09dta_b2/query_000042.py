import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_se'].copy()
    n4 = tables['ii_inr'].copy()
    n5 = tables['ii_ah'].copy()
    n6 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['ah03d'] == 1) & (n9['se01e'] == 3) & (n9['inr02i'] == 3) & (n9['crh04_1'] == 1)].copy()
    n11 = tables['ii_portad'].copy()
    n12 = tables['ii_crh'].copy()
    n13 = n12[(n12['crh04_1'] == 1)].copy()
    n14 = n11.merge(n13, left_on='folio', right_on='folio', how='inner', sort=False)
    n15 = pd.DataFrame({'avg_age_debt_reporters': [n14['edad'].mean()]})
    if len(n15) != 1:
        raise ValueError('scalar_filter n16: scalar branch n15 must return exactly one row, got ' + str(len(n15)))
    n16_scalar = n15['avg_age_debt_reporters'].item()
    n16 = n10[n10['edad'] < n16_scalar].copy()
    n17 = n16.sort_values('edad', ascending=True, kind='stable')
    n18 = n17[['folio', 'edad', 'ent', 'crh04_1', 'ah03d', 'se01e', 'inr02i']].copy()
    n19 = n18.head(7)

    return n19