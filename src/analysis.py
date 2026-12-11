# src/analysis.py
import pandas as pd
import numpy as np
from scipy import stats
from math import pow


def state_results(df):
    """Remove the national 'Totals' rows."""
    return df[df['State'] != 'Totals'].copy()


def swing_data(df):
    """State rows without 1980 (no prior election, so no swing)."""
    out = state_results(df)
    return out[out['Year'] != 1980].sort_values(['State', 'Year']).copy()


def autocorrelation_data(df, exclude_years=()):
    """Pair each state's swing with its previous swing."""
    swing = swing_data(df)
    swing['Previous Swing'] = swing.groupby('State')['D Adj Margin Swing'].shift(1)
    out = swing.dropna(subset=['Previous Swing', 'D Adj Margin Swing'])
    return out[~out['Year'].isin(exclude_years)].copy()


def overall_autocorrelation(df, exclude_years=()):
    autocorr_df = autocorrelation_data(df, exclude_years)
    correlation = autocorr_df['Previous Swing'].corr(autocorr_df['D Adj Margin Swing'])
    return correlation


def swing_summary_by_state(df):
    return (swing_data(df).groupby('State')['D Adj Margin Swing'].agg(['mean', 'std']).reset_index())


INCUMBENT_RUNNING = {
    1988: False, 1992: True, 1996: True, 2000: False, 2004: True,
    2008: False, 2012: True, 2016: False, 2020: True, 2024: False,
}


def swing_correlation_by_year(df, method='pearson', confidence=0.95, weighted=False):
    data = autocorrelation_data(df)
    data['Total Votes'] = data['R Votes'] + data['D Votes']
    crit = stats.norm.ppf(0.5 + confidence / 2)
    rows = []
    for year, g in data.groupby('Year'):
        n = len(g)
        if weighted:
            cov_mat = np.cov(g['Previous Swing'], g['D Adj Margin Swing'], aweights=g['Total Votes'], rowvar=False)
            r = cov_mat[0,1]*pow(cov_mat[0,0],-0.5)*pow(cov_mat[1,1],-0.5)
        else:
            r = g['Previous Swing'].corr(g['D Adj Margin Swing'], method=method)
        se = np.sqrt((1.06 if method == 'spearman' else 1.0) / (n - 3))
        z = np.arctanh(r)
        rows.append({'Year': year, 'n': n, 'r': r,
                     'CI Low': np.tanh(z - crit * se), 'CI High': np.tanh(z + crit * se)})
    out = pd.DataFrame(rows)
    out['Incumbent Running'] = out['Year'].map(INCUMBENT_RUNNING)
    out['Method'] = method
    return out


def correlation_permutation_test(df, method='pearson', alternative='two-sided'):
    """Test whether swing correlations differ between incumbent and non-incumbent elections.

    With 5 elections per group there are only 252 possible splits, so SciPy
    enumerates all of them and the p-value is exact.
    """
    by_year = swing_correlation_by_year(df, method=method)
    incumbent = by_year.loc[by_year['Incumbent Running'], 'r']
    no_incumbent = by_year.loc[~by_year['Incumbent Running'], 'r']

    def mean_difference(x, y, axis=-1):
        return np.mean(x, axis=axis) - np.mean(y, axis=axis)

    res = stats.permutation_test(
        (incumbent.to_numpy(), no_incumbent.to_numpy()),
        statistic=mean_difference,
        permutation_type='independent',
        alternative=alternative,
    )
    return {
        'method': method,
        'mean r (incumbent)': incumbent.mean(),
        'mean r (no incumbent)': no_incumbent.mean(),
        'difference (incumbent - no incumbent)': res.statistic,
        'p-value': res.pvalue,
    }
