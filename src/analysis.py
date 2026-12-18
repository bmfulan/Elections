# src/analysis.py
import pandas as pd
import numpy as np
from scipy import stats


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
    if weighted and method != 'pearson':
        raise ValueError("Weighted correlation is only implemented for Pearson.")
    data = autocorrelation_data(df)
    data['Total Votes'] = (data['R Votes'] + data['D Votes']).astype('int64')
    crit = stats.norm.ppf(0.5 + confidence / 2)
    rows = []
    if weighted:
        for year, g in data.groupby('Year'):
            n = len(g)
            c = np.cov(g['Previous Swing'], g['D Adj Margin Swing'], aweights=g['Total Votes'])
            r = c[0, 1] / np.sqrt(c[0, 0] * c[1, 1])
            n_eff = g['Total Votes'].sum() ** 2 / (g['Total Votes'] ** 2).sum()
            se = np.sqrt(1.0 / (n_eff - 3))
            z = np.arctanh(r)
            rows.append({'Year': year, 'n': n, 'n_eff': n_eff, 'r': r, 'CI Low': np.tanh(z - crit * se), 'CI High': np.tanh(z + crit * se)})
    else:
        for year, g in data.groupby('Year'):
            n = len(g)
            r = g['Previous Swing'].corr(g['D Adj Margin Swing'], method=method)
            se = np.sqrt((1.06 if method == 'spearman' else 1.0) / (n - 3))
            z = np.arctanh(r)
            rows.append({'Year': year, 'n': n, 'r': r, 'CI Low': np.tanh(z - crit * se), 'CI High': np.tanh(z + crit * se)})
    out = pd.DataFrame(rows)
    out['Incumbent Running'] = out['Year'].map(INCUMBENT_RUNNING)
    out['Method'] = method
    out['Weighted'] = weighted
    return out


def correlation_permutation_test(df, method='pearson', alternative='two-sided', weighted=False):
    by_year = swing_correlation_by_year(df, method=method, weighted=weighted)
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


def margin_persistence_by_year(df, method='pearson', exclude_states=('District of Columbia',),
                               confidence=0.95):
    """Correlate each election's state Adjusted Margins with the previous election's.

    'Year' is the later election of each pair (e.g. 2024 = 2020 vs 2024).
    DC is excluded by default: at roughly +80 every year it is an extreme point
    that inflates Pearson r on its own.
    """
    wide = (state_results(df)
            .loc[lambda d: ~d['State'].isin(exclude_states)]
            .pivot(index='State', columns='Year', values='D Adj Margin'))
    years = list(wide.columns)
    crit = stats.norm.ppf(0.5 + confidence / 2)
    rows = []
    for prev_year, year in zip(years, years[1:]):
        pair = wide[[prev_year, year]].dropna()
        n = len(pair)
        r = pair[prev_year].corr(pair[year], method=method)
        se = np.sqrt((1.06 if method == 'spearman' else 1.0) / (n - 3))
        z = np.arctanh(r)
        rows.append({'Year': year, 'Previous Year': prev_year, 'n': n, 'r': r,
                     'CI Low': np.tanh(z - crit * se), 'CI High': np.tanh(z + crit * se)})
    out = pd.DataFrame(rows)
    out['Method'] = method
    return out


def margin_spread_by_year(df, exclude_states=('District of Columbia',)):
    """Summary of how far states sit from the national result each year."""
    data = state_results(df).loc[lambda d: ~d['State'].isin(exclude_states)]
    g = data.groupby('Year')['D Adj Margin']
    return pd.DataFrame({
        'Std Dev': g.std(),
        'IQR': g.quantile(0.75) - g.quantile(0.25),
        'Median': g.median(),
    }).reset_index()