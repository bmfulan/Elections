# src/main.py
from data import load_data
from analysis import autocorrelation_data, state_results, swing_correlation_by_year
from plots import plot_swing_autocorrelation, plot_state_margins, plot_adj_margin_heatmap, plot_swing_correlation_by_year

if __name__ == '__main__':
    df = load_data()
    plot_swing_autocorrelation(autocorrelation_data(df, exclude_years=[1988]))
    plot_state_margins(df)
    plot_adj_margin_heatmap(state_results(df))
    plot_swing_correlation_by_year(swing_correlation_by_year(df))