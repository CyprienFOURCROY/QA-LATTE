import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[['edad', 'folio', 'ah03a']].copy()
    n6 = tables['ii_in'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ah03a'] == 1.0) & (n7['in02a10'] > 0.0)].copy()
    n9 = pd.DataFrame({'avg_age_owners_with_gov_income': [n8['edad'].mean()]})
    n10 = tables['ii_portad'].copy()
    n11 = n10[(n10['ent'] == 20.0)].copy()
    n12 = pd.DataFrame({'state_avg_age': [n11['edad'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['state_avg_age'].item()
    n13 = n9[n9['avg_age_owners_with_gov_income'] > n13_scalar].copy()

    return n13