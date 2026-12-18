# Analysis of US Presidential Elections, 1980-2024

## Raw and Adjusted Margins Defined

This project concerns presidential elections in the United States from 1980 to 2024.  The main focus will be on the margin of the two-party vote share in each state (that is, votes for third-party candidates are excluded). For example, in the 2008 election in Pennsylvania, Democrat Barack Obama received 3,276,363 votes (55.23%) and Republican John McCain received 2,655,885 votes (44.77%). I call the difference between these vote shares (D minus R, in percentage points) the "(Democratic) Raw Margin". So for Pennsylvania in 2008, the Raw Margin would be 55.23 - 44.77 = 10.46.

A state's vote margin can be thought of as consisting of two components: the national vote margin and the state's deviation from the national margin. That second component is useful for analyzing how states shift relative to each other from election to election and how these shifts contribute to the Electoral College results. I define a state's "(Democratic) Adjusted Margin" by subtracting the national Democratic margin of the two-party vote share from the Raw Margin of that state. In the previous example, Barack Obama won the national popular vote in the 2008 election by 7.36 percentage points, so the Adjusted Margin for Pennsylvania would be 10.46 - 7.36 = 3.10.

## An Example: Wisconsin

To illustrate these concepts, it is helpful to focus on the example of a single state. I chose Wisconsin, a key swing state in recent elections.

![Wisconsin](figures/wisconsin_raw_vs_adjusted.png)
*Raw Margin and Adjusted Margin in Wisconsin, 1980-2024*

This chart shows both the Raw Margin and the Adjusted Margin for Wisconsin in each election from 1980 to 2024. The Raw Margin is positive in years when the Democratic candidate won Wisconsin, and negative in years when the Republican candidate won the state. By contrast, the Adjusted Margin is positive when the Democratic candidate performed better in Wisconsin than in the national popular vote, and negative in years when they performed worse. Each measure can vary independently from the other based on state and national trends. In 2020, the Raw Margin was positive but the Adjusted Margin was negative, meaning that the Democratic candidate, Joe Biden, won Wisconsin but by less than he won the national popular vote. This was reversed in 2024, when the Raw Margin was negative but the Adjusted Margin was positive. In that case, Democrat Kamala Harris performed better in Wisconsin than she did nationally but still lost the state.

## State-by-State Patterns

We can use the Adjusted Margin to examine how each state's voting patterns have changed over time.

![Adjusted margin heatmap](figures/adj_margin_heatmap.png)
*Adjusted Margin by state, 1980–2024. Blue means more Democratic than the nation, red more Republican.*

This chart shows the Adjusted Margin for every state for each of the elections from 1980 to 2024. Some states (Massachusetts, Nebraska) consistently vote to the left or to the right of the nation, while others (Michigan, Wisconsin) vary from election to election. Some states (West Virginia) went from generally left-leaning to generally right-leaning; others (Colorado) did the opposite. Some (Arkansas) were previously competitive but have recently leaned in one direction consistently, and the reverse is true for others (Nevada). No state consistently shifted in the same direction in every election, even states like California with a clear overall trend.

## Swing Correlations

Do states that shifted in one direction keep shifting that way in the next election, or do they partly reverse? By looking at the Adjusted Margin, we can factor out swings in the national popular vote and focus on how states swing relative to each other.

![Swing correlation by year](figures/swing_correlation_by_year.png)
*Correlation in the swing in the Adjusted Margin for the given election with the swing for the previous election, 1988-2024*

For each election from 1988 on, I correlate every state's change in Adjusted Margin since the previous election (the 2024 swing is 2020 → 2024) with the change that preceded it (the 2020 swing, 2016 → 2020). A negative correlation means partial reversal; a positive one means momentum. The chart shows that correlation, r, for each election, with 95% confidence intervals. Elections where the incumbent president ran for re-election are noted with orange markers; elections with no incumbent president running are marked in blue. This involves some judgment calls, particularly for 2024, where the incumbent president (Joe Biden) initially ran for re-election but eventually withdrew (and was replaced by the incumbent vice president, Kamala Harris). 2024 also involved a candidate, Donald Trump, who had previously served as president; no other election in this analysis featured such a candidate. Additionally, the elections of 1988 and 2000 each had the incumbent vice president (George H.W. Bush and Al Gore, respectively) running to succeed the term-limited presidents they served under. I chose to designate these elections as "no incumbent running" since the sitting president did not appear on the ballot, but each of them could arguably be treated as an in-between case.

The swing correlation for the combined dataset is very close to zero (r = -0.003). Looking at individual election years, I observe that whether or not the incumbent president runs appears to make a difference in the swing correlation based on the chart. All five elections with no incumbent have a positive correlation, while four of the five elections with an incumbent have a negative correlation (and the fifth, 1996, has a positive r value that is lower than each of the five no-incumbent elections). To make these observations more rigorous, I ran a (two-sided) permutation test to check the significance of the incumbent/no incumbent grouping. The difference in the mean r value between the two groups (no-incumbent minus incumbent) was 0.4705 with a p-value of 0.0079, suggesting that the difference in swing correlations between elections with and without an incumbent is significant. This is the smallest possible p-value for a two-sided permutation test with ten elections divided into two groups of five, and it results from every no-incumbent year having a higher r value than every incumbent year. It is worth noting that because I ran this test after observing the pattern from the chart, the p-value alone may overstate the significance of the result; it may not generalize to elections outside the sample. Because the result is based on the ordering of the r values of a small number of elections, it is affected by small differences; in particular, if 1996 (r = 0.044) and 2016 (r = 0.048) were reversed, p would rise to about 0.016. The result also depends on the judgment calls I described above to designate 1988, 2000, and 2024 as no-incumbent elections.

I repeated the analysis using Spearman's rank correlation coefficient instead of the Pearson correlation coefficient to check whether the correlations were being driven by a few outlier states. This produced very similar results, with correlation values for every election without an incumbent higher than those for every election with one. I also repeated the analysis with each state weighted by the total number of (two-party) votes cast so that changes in individual voter behavior have the same effect regardless of the size of the voter's state. This also produced similar results with the same incumbent/no-incumbent pattern.

Note that each election result reflects a combination of several factors. Some are specific to a single election (such as Republican overperformance in Utah in 2012 due to Mitt Romney's presence on the ballot) and naturally lead to a reversal in the following election. (Pure statistical noise around a fixed lean would produce an r value of -0.5.) Others, such as changing demographics, are tied to longer-term trends and tend to produce shifts in the same direction from election to election. The value of the swing correlation incorporates a balance of these factors, and so it is important to note that a single r value can show the direction of a shift but not why it occurs.

## Margin Persistence and Spread

![Margin persistence by year](figures/margin_persistence_by_year.png)
*Correlation of each state's Adjusted Margin for the given election with that of the previous election, 1984-2024*

![Margin spread by year](figures/margin_spread_by_year.png)
*Spread of state Adjusted Margins by year, 1980-2024*