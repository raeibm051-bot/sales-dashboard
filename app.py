"""Flask server: dashboard page + JSON API over SQLite."""
import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB = "sales.db"

def query(sql, args=()):
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()

def where(*allowed):
    """Parameterised WHERE clause from the request's filters."""
    parts, args = [], []
    for key in allowed:
        value = request.args.get(key)
        if value:
            parts.append(f"{key} = ?"); args.append(value)
    return (" WHERE " + " AND ".join(parts)) if parts else "", args

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/filters")
def filters():
    return jsonify(years=[r["year"] for r in query("SELECT DISTINCT year FROM sales ORDER BY year")],
                   regions=[r["region"] for r in query("SELECT DISTINCT region FROM sales ORDER BY region")])

@app.route("/api/dashboard")
def dashboard():
    w, a = where("year", "region")
    kpi = query("SELECT ROUND(COALESCE(SUM(revenue_usd),0)) revenue, COUNT(*) orders, "
                "COALESCE(SUM(quantity),0) units, ROUND(COALESCE(AVG(revenue_usd),0)) avg_order "
                "FROM sales" + w, a)[0]
    # Growth is computed over all years, so the first quarter of a selected year
    # is still compared with the previous quarter.
    rw, ra = where("region")
    trend = query("SELECT year, year || ' Q' || quarter period, ROUND(SUM(revenue_usd)) revenue "
                  "FROM sales" + rw + " GROUP BY year, quarter ORDER BY year, quarter", ra)
    previous = None
    for row in trend:
        row["growth"] = round((row["revenue"] / previous - 1) * 100, 1) if previous else None
        previous = row["revenue"]
    year = request.args.get("year")
    if year:
        trend = [r for r in trend if str(r["year"]) == year]
    yw, ya = where("year")   # regional comparison always shows every region
    return jsonify(
        kpi=kpi, trend=trend,
        regions=query("SELECT region, ROUND(SUM(revenue_usd)) revenue FROM sales" + yw +
                      " GROUP BY region ORDER BY revenue DESC", ya),
        products=query("SELECT p.product, ROUND(SUM(s.revenue_usd)) revenue FROM sales s "
                       "JOIN products p USING(product_id)" + w +
                       " GROUP BY p.product ORDER BY revenue DESC LIMIT 5", a),
        categories=query("SELECT p.category, ROUND(SUM(s.revenue_usd)) revenue FROM sales s "
                         "JOIN products p USING(product_id)" + w + " GROUP BY p.category", a))

if __name__ == "__main__":
    app.run(debug=False, port=5000)
