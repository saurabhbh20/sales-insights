# Sales Insights: Where Is Revenue Falling?

An analysis of 148,395 sales by a computer hardware supplier in India, from October 2017 to June 2020. SQL cleans the data and answers the questions, and Python draws the charts and prepares a file for Tableau.

## What I found

**1. Revenue is falling, but not at the biggest customer.** From January to May 2020, revenue was 10.6% lower than in the same months of 2019. The largest customer was almost flat (61.2 to 60.3 million rupees), while everyone else together fell 17.5%.

**2. The business leans heavily on one customer.** Electricalsara Stores brings in 42% of all revenue and 79% of Delhi NCR's. Delhi NCR is itself 53% of the company. Its share is growing, from 42.9% to 47.3% in a year.

**3. Ahmedabad and Bhopal need attention first.** They lost the most revenue (4.8 and 3.7 million rupees), more than Delhi NCR, which is several times larger.

![Change by market](reports/market_change.png)
![Largest customers](reports/customer_share.png)
![Monthly revenue](reports/monthly_revenue.png)

## Problems in the data

| Problem | What I did |
|---|---|
| 37% of sales, worth 48% of revenue, use product codes missing from the product table | Kept them with a `LEFT JOIN`. An `INNER JOIN` would silently lose almost half the revenue |
| Two sales are in US dollars | Converted at an assumed 75 rupees |
| Stray line endings in some text columns | Removed while loading |
| June 2020 stops on the 26th | Compared January to May only |
| Profit margins are spread evenly between -35% and +40% | Drew no conclusions about profit. Real margins would not look like this, so they were probably generated at random |

## Files

- `sql/clean.sql` builds one clean table
- `sql/data_checks.sql` finds the problems above
- `sql/questions.sql` answers the business questions
- `src/build_database.py` loads the MySQL export into SQLite, so no database server is needed
- `src/analyse.py` runs everything and saves the charts and `data/tableau_extract.csv`

## Run it

The data is not included, because it belongs to codebasics. Get `db_dump_version_2.sql` from their [Sales Insights project](https://codebasics.io/resources/end-to-end-sales-insights-project-using-tableau) and put it in a folder called `data`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/analyse.py
pytest
```

## Credits

The dataset and the original idea come from the codebasics Sales Insights tutorial. The SQL, code, charts and findings in this repository are separate from the tutorial's. Built with the help of an AI coding assistant.
