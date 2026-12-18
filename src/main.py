# src/main.py
import json
from data import load_data
from analysis import autocorrelation_data, state_results, swing_correlation_by_year, overall_autocorrelation, correlation_permutation_test, margin_persistence_by_year, margin_spread_by_year
from plots import plot_swing_autocorrelation, plot_state_margins, plot_adj_margin_heatmap, plot_swing_correlation_by_year, plot_margin_persistence_by_year, plot_margin_spread_by_year
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent.parent / 'results'

if __name__ == '__main__':
    df = load_data()
    plot_swing_autocorrelation(autocorrelation_data(df, exclude_years=[1988]))
    plot_state_margins(df)
    plot_adj_margin_heatmap(state_results(df))
    plot_swing_correlation_by_year(swing_correlation_by_year(df))
    plot_swing_correlation_by_year(swing_correlation_by_year(df, method='spearman'))
    plot_swing_correlation_by_year(swing_correlation_by_year(df, weighted=True))
    plot_margin_spread_by_year(df)
    plot_margin_persistence_by_year(margin_persistence_by_year(df))

    RESULTS_DIR.mkdir(exist_ok=True)
    stats_summary = {
        'overall r': overall_autocorrelation(df),
        'permutation test (pearson)': correlation_permutation_test(df),
        'permutation test (spearman)': correlation_permutation_test(df, method='spearman'),
        'permutation test (pearson, vote-weighted)': correlation_permutation_test(df, weighted=True),
    }
    with open(RESULTS_DIR / 'summary_stats.json', 'w') as f:
        json.dump(stats_summary, f, indent=2, default=float)

    swing_correlation_by_year(df).to_csv(RESULTS_DIR / 'swing_correlation_by_year.csv', index=False)
    swing_correlation_by_year(df, method='spearman').to_csv(RESULTS_DIR / 'swing_correlation_by_year_spearman.csv', index=False)
    swing_correlation_by_year(df, weighted=True).to_csv(RESULTS_DIR / 'swing_correlation_by_year_weighted.csv', index=False)
    margin_spread_by_year(df).to_csv(RESULTS_DIR / 'margin_spread_by_year.csv', index=False)
    margin_persistence_by_year(df).to_csv(RESULTS_DIR / 'margin_persistence_by_year.csv', index=False)