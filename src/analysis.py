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
    print(f"r = {correlation:.3f}")


def swing_summary_by_state(df):
    return (swing_data(df).groupby('State')['D Adj Margin Swing'].agg(['mean', 'std']).reset_index())


INCUMBENT_RUNNING = {
    1988: False, 1992: True, 1996: True, 2000: False, 2004: True,
    2008: False, 2012: True, 2016: False, 2020: True, 2024: False,
}


def swing_correlation_by_year(df, method='pearson', confidence=0.95):
    data = autocorrelation_data(df)
    crit = stats.norm.ppf(0.5 + confidence / 2)
    rows = []
    for year, g in data.groupby('Year'):
        n = len(g)
        r = g['Previous Swing'].corr(g['D Adj Margin Swing'], method=method)
        se = np.sqrt((1.06 if method == 'spearman' else 1.0) / (n - 3))
        z = np.arctanh(r)
        rows.append({'Year': year, 'n': n, 'r': r,
                     'CI Low': np.tanh(z - crit * se), 'CI High': np.tanh(z + crit * se)})
    out = pd.DataFrame(rows)
    out['Incumbent Running'] = out['Year'].map(INCUMBENT_RUNNING)
    return out


def correlation_permutation_test(df):
    def stat_func(x, y, axis):
        return np.mean(x, axis=axis) - np.mean(y, axis=axis)

    data = autocorrelation_data(df)
    incumbment = []
    no_incumbment = []

    for year, g in data.groupby('Year'):
        r = g['Previous Swing'].corr(g['D Adj Margin Swing'])
        if INCUMBENT_RUNNING[year]:
            incumbment.append(r)
        else:
            no_incumbment.append(r)

    res = stats.permutation_test(
        (incumbment, no_incumbment),
        statistic=stat_func,
        permutation_type="independent",
        alternative="two-sided",
    )

    return (res.statistic,res.pvalue)
