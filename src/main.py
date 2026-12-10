# src/main.py
from data import load_data
from analysis import autocorrelation_data, state_results, swing_correlation_by_year, overall_autocorrelation, correlation_permutation_test
from plots import plot_swing_autocorrelation, plot_state_margins, plot_adj_margin_heatmap, plot_swing_correlation_by_year
# from pathlib import Path

if __name__ == '__main__':
    df = load_data()
    # plot_swing_autocorrelation(autocorrelation_data(df, exclude_years=[1988]))
    plot_state_margins(df)
    plot_adj_margin_heatmap(state_results(df))
    plot_swing_correlation_by_year(swing_correlation_by_year(df))
    # plot_swing_correlation_by_year(swing_correlation_by_year(df, method='spearman'), outfile=Path(__file__).resolve().parent.parent / 'figures' / 'swing_correlation_by_year_Spearman.png')
    # overall_autocorrelation(df)
    # mean_diff, pval = correlation_permutation_test(df)
    # print(f"Mean Difference: {mean_diff:.4f}")
    # print(f"p-value: {pval:.4f}")