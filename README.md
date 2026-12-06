# Global Sales Dashboard

Interactive sales dashboard for a multinational company, built for DSAI 203
Data Integration and Visualization at Zewail City.

## What it does
Combines regional Excel sales data (four currencies) into one SQLite database
and shows quarterly revenue, growth, regional comparison, top products and
category share in a web dashboard with Year and Region filters.

## Tech stack
Python, pandas, SQLite, Flask, JavaScript, amCharts 5

## How to run
1. Install Python 3.10 or newer.
2. Install packages: `pip install -r requirements.txt`
3. Load the data: `python etl.py`
4. Start the server: `python app.py`
5. Open http://127.0.0.1:5000

An internet connection is needed because amCharts loads from its CDN.

## Project structure
- `data/regional_sales.xlsx`: source data (synthetic)
- `generate_data.py`: creates the sample data
- `etl.py`: cleans, converts to USD, loads the database
- `app.py`: Flask server and API
- `templates/`, `static/`: web interface

## Note
The data is synthetic and the exchange rates are fixed illustrative values.

## Author
Raghad Ibrahim Mahmoud Younes
