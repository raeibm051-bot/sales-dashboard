"""ETL: Excel sheets -> cleaned, currency-normalised SQLite star schema."""
import sqlite3
import pandas as pd

SRC, DB = "data/regional_sales.xlsx", "sales.db"

def run():
    sheets = pd.read_excel(SRC, sheet_name=None)                       # Extract
    products = sheets.pop("Products")
    rates = sheets.pop("Rates")
    sales = pd.concat([df.assign(region=name) for name, df in sheets.items()], ignore_index=True)
    raw = len(sales)
    sales = sales.drop_duplicates()                                    # Transform
    duplicates = raw - len(sales)
    missing = int(sales["quantity"].isna().sum())
    sales = sales.dropna(subset=["quantity"])
    sales = sales.merge(rates, on="currency", validate="many_to_one")
    sales["quantity"] = sales["quantity"].astype(int)
    sales["revenue_usd"] = (sales["quantity"] * sales["unit_price_local"] / sales["per_usd"]).round(2)
    d = pd.to_datetime(sales["order_date"])
    sales["order_date"] = d.dt.strftime("%Y-%m-%d")
    sales["year"] = d.dt.year
    sales["quarter"] = d.dt.quarter

    con = sqlite3.connect(DB)                                          # Load
    con.executescript("""
      DROP TABLE IF EXISTS sales; DROP TABLE IF EXISTS products;
      CREATE TABLE products(product_id TEXT PRIMARY KEY, product TEXT, category TEXT, list_price_usd REAL);
      CREATE TABLE sales(order_id INTEGER PRIMARY KEY, order_date TEXT, year INTEGER, quarter INTEGER,
        region TEXT, country TEXT, product_id TEXT REFERENCES products(product_id),
        quantity INTEGER, unit_price_local REAL, currency TEXT, revenue_usd REAL);
      CREATE INDEX ix_sales_filter ON sales(year, region);
    """)
    products.to_sql("products", con, if_exists="append", index=False)
    cols = ["order_id","order_date","year","quarter","region","country","product_id",
            "quantity","unit_price_local","currency","revenue_usd"]
    sales[cols].to_sql("sales", con, if_exists="append", index=False)
    con.commit(); con.close()
    print(f"Read {raw} rows, removed {duplicates} duplicates and {missing} incomplete, loaded {len(sales)}")

if __name__ == "__main__":
    run()
