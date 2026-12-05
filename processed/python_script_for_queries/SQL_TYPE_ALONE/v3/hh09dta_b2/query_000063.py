import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 14) & (n5['edad'] > 30)].copy()
    n7 = pd.DataFrame({'avg_robberies_since_2005': [n6['vlh18a'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_robberies_since_2005'].item()
    n8 = n6[n6['vlh18a'] > n8_scalar].copy()
    n9 = pd.DataFrame({'mean_age_high_risk': [n8['edad'].mean()], 'mean_gov_program_income': [n8['in02a10'].mean()]})
    n10 = n9[['mean_age_high_risk', 'mean_gov_program_income']].copy()

    return n10