"""Run the SQL, save the result tables and charts, and export one clean file for Tableau."""
import re
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from build_database import DATABASE, ROOT, build

REPORTS, SQL = ROOT / "reports", ROOT / "sql"
BLUE, GREY, RED = "#2f6690", "#b8c0c8", "#c8553d"


def read_queries(path):
    """Split a file at each '-- name:' line into {name: query}."""
    parts = re.split(r"(?m)^-- name: (.+)$", path.read_text(encoding="utf-8"))
    return dict(zip(parts[1::2], parts[2::2]))


def monthly_chart(con):
    df = pd.read_sql("SELECT month, SUM(revenue) / 1e6 AS revenue FROM clean_sales "
                     "GROUP BY month ORDER BY month", con, parse_dates=["month"])
    df = df[(df["month"] > "2017-10-01") & (df["month"] < "2020-06-01")]  # full months only
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(df["month"], df["revenue"], color=GREY, label="Month")
    ax.plot(df["month"], df["revenue"].rolling(6).mean(), color=BLUE, lw=2.5, label="6-month average")
    ax.set(ylim=(0, None), ylabel="Revenue, million rupees", title="Monthly revenue")
    ax.legend(frameon=False, loc="lower left")
    save(fig, ax, "monthly_revenue.png")


def customer_chart(con):
    df = pd.read_sql("SELECT customer_name, SUM(revenue) AS revenue FROM clean_sales "
                     "GROUP BY 1 ORDER BY 2 DESC", con)
    df["share"] = 100 * df["revenue"] / df["revenue"].sum()
    top = df.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    bars = ax.barh(top["customer_name"], top["share"], color=[GREY] * 9 + [BLUE])
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set(xlabel="Share of all revenue (%)", title="Ten largest customers")
    save(fig, ax, "customer_share.png")


def market_change_chart(df):
    df = df[df["change_m"].abs() >= 0.1].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    bars = ax.barh(df["market_name"], df["change_m"], color=[RED if v < 0 else BLUE for v in df["change_m"]])
    ax.bar_label(bars, fmt="%+.1f", padding=3)
    ax.axvline(0, color="black", lw=0.8)
    ax.margins(x=0.12)
    ax.set(xlabel="Change in revenue, million rupees", title="January to May: 2020 compared with 2019")
    save(fig, ax, "market_change.png")


def save(fig, ax, name):
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(REPORTS / name, dpi=130)
    plt.close(fig)


def main():
    REPORTS.mkdir(exist_ok=True)
    build()
    con = sqlite3.connect(DATABASE)
    con.executescript((SQL / "clean.sql").read_text(encoding="utf-8"))

    results = {}
    for file in ("data_checks.sql", "questions.sql"):
        for name, query in read_queries(SQL / file).items():
            results[name] = pd.read_sql(query, con)
            print(f"\n{name}\n{results[name].to_string(index=False)}")

    monthly_chart(con)
    customer_chart(con)
    market_change_chart(next(df for name, df in results.items() if name.startswith("2.")))

    extract = ROOT / "data" / "tableau_extract.csv"
    pd.read_sql("SELECT * FROM clean_sales", con).to_csv(extract, index=False)
    con.close()
    print(f"\nTableau file saved to {extract}")


if __name__ == "__main__":
    main()
