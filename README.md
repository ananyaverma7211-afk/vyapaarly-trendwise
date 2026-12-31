# Vyapaarly TrendWise

A tool for Rajesh, salesman at Surjeet Saho footwear shop, Rajendra Nagar, to compare shop prices
with online prices and see recorded demand.

## Status: incomplete
- **Real shop data has not been collected yet**, so there is no real output to show.
- Only one photo from the visit so far.
- What Rajesh asked for (knowing what is in trend) is not fully built.

## Run
Needs Python 3.10 or newer.

    pip install -r requirements.txt
    streamlit run app.py

The app reads `data/data.csv`, which currently has column names only.

## What it can do once data is added
- Compare shop price with a noted online price, with an adjustable gap limit.
- Flag prices below purchase cost.
- Total enquiries and sales, and list lost-sale reasons if recorded.

## What it gets wrong or cannot do
- It does not fetch online prices or find trends outside the shop's own records.
- It does not know why a customer did not buy unless that is recorded.
- Bad values are warned about, but that row is still counted in some totals.
- ## About the data
data/data.csv holds sample rows to show how the app works. Their source is not verified. They are not presented as fieldwork.
## Demo video
[Watch the demo](https://drive.google.com/file/d/1o8Y8p8sTHuENN5xhgTa-hEuI7i7w4p3q/view?usp=drivesdk)
