import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_database import build, read_rows

DUMP = """INSERT INTO `customers` VALUES ('C1','Bob\\'s (Main) Store','E-Commerce');
INSERT INTO `markets` VALUES ('M1','Chennai','South');
INSERT INTO `products` VALUES ('P1','Own Brand\\r');
INSERT INTO `transactions` VALUES ('P1','C1','M1','2019-01-05',2,100,'INR',0.1,10,90),('P9','C1','M1','2019-01-06',1,10,'USD',0.1,75,675),('P1','C1','M1','2019-01-07',1,-1,'INR',0,0,0);
"""


@pytest.fixture
def con(tmp_path):
    (tmp_path / "dump.sql").write_text(DUMP, encoding="utf-8")
    build(tmp_path / "dump.sql", tmp_path / "test.db")
    connection = sqlite3.connect(tmp_path / "test.db")
    connection.executescript((ROOT / "sql" / "clean.sql").read_text(encoding="utf-8"))
    yield connection
    connection.close()


def test_reader_handles_quotes_brackets_and_stray_line_endings():
    assert read_rows(DUMP.splitlines()[0]) == [["C1", "Bob's (Main) Store", "E-Commerce"]]
    assert read_rows(DUMP.splitlines()[2]) == [["P1", "Own Brand"]]


def test_dollars_are_converted_and_invalid_sales_removed(con):
    assert con.execute("SELECT revenue FROM clean_sales ORDER BY order_date").fetchall() == [(100,), (750,)]


def test_sales_with_an_unknown_product_are_kept(con):
    row = con.execute("SELECT product_type FROM clean_sales WHERE product_code = 'P9'").fetchone()
    assert row == ("Not in product table",)
