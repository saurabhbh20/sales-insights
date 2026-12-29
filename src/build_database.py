"""Load the MySQL export into a small SQLite file, so no database server is needed."""
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DUMP = ROOT / "data" / "db_dump_version_2.sql"
DATABASE = ROOT / "data" / "sales.db"

COLUMNS = {
    "customers": "customer_code TEXT, customer_name TEXT, customer_type TEXT",
    "date": "date TEXT, month_start TEXT, year INTEGER, month_name TEXT, month_label TEXT",
    "markets": "market_code TEXT, market_name TEXT, zone TEXT",
    "products": "product_code TEXT, product_type TEXT",
    "transactions": "product_code TEXT, customer_code TEXT, market_code TEXT, order_date TEXT, "
                    "quantity INTEGER, amount REAL, currency TEXT, margin_rate REAL, "
                    "margin REAL, cost REAL",
}

# A quoted text value, a number or NULL
VALUE = re.compile(r"'((?:[^'\\]|\\.|'')*)'|(NULL)|(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)")
ROW = re.compile(r"\((?:'(?:[^'\\]|\\.|'')*'|[^()'])*\)")


def parse_value(match):
    text, null, number = match.groups()
    if null:
        return None
    if number is not None:
        return float(number)
    # The export has stray line endings (\r) stuck to some text values
    return text.replace("\\r", "").replace("\\'", "'").replace("''", "'").strip()


def read_rows(line):
    values = line.split(" VALUES ", 1)[1]
    return [[parse_value(m) for m in VALUE.finditer(row)] for row in ROW.findall(values)]


def build(dump=DUMP, database=DATABASE):
    if not Path(dump).exists():
        raise SystemExit(f"Put the data file at {dump}. See the README for where to get it.")
    Path(database).unlink(missing_ok=True)
    counts = {}
    con = sqlite3.connect(database)
    for table, columns in COLUMNS.items():
        con.execute(f'CREATE TABLE "{table}" ({columns})')
    with open(dump, encoding="utf-8") as f:
        for line in f:
            found = re.match(r"INSERT INTO `(\w+)` VALUES ", line)
            if found and found.group(1) in COLUMNS:
                table, rows = found.group(1), read_rows(line)
                marks = ",".join("?" * (COLUMNS[table].count(",") + 1))
                con.executemany(f'INSERT INTO "{table}" VALUES ({marks})', rows)
                counts[table] = counts.get(table, 0) + len(rows)
    con.commit()
    con.close()
    return counts


if __name__ == "__main__":
    for table, n in build().items():
        print(f"{table:<13}{n:>8,} rows")
