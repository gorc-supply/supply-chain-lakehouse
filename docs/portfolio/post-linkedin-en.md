# LinkedIn post (English)

> Suggested image: `images/12-pbi-abc-xyz-intermitencia.png`. Numbers come from `docs/resultados/05-intermitencia.csv`
> and `docs/resultados/10-abc-por-intermitencia.csv`.

---

Anyone who plans demand knows there is no single forecasting method for a whole portfolio. I wanted to measure it on
public data.

I took M5, Walmart's daily sales for 30,000 item-store series, and built a lakehouse from scratch on Databricks Free
Edition with dbt and Power BI, at zero cost.

The finding that stuck with me: at daily grain, 73% of the series are intermittent, and they carry 49% of the value of
the A items. That is exactly where moving averages and exponential smoothing fail. Viewed weekly, half of those series
become smooth. Weekly replenishment planning is not just convenient; it is what makes the item forecastable.

Along the way: a dbt macro that unpivots the wide format, an incremental merge fact table (59 million rows), window
functions for ABC, XYZ and Syntetos-Boylan, 99 tests on every build, and a Power BI report generated as code.

I also left 30 SQL exercises on the same tables, because the real goal was getting better at SQL, not just shipping a
repo.

https://github.com/gorc-supply/supply-chain-lakehouse

#SupplyChain #DemandPlanning #SQL #dbt #Databricks #PowerBI
