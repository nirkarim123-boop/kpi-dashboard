# Store KPI Dashboard (Streamlit)

E-Commerce Systems (EC-B3) – Session 9, Task 1: Custom KPI dashboard application.

The store manager sees yesterday's business at a glance:

- **KPIs for yesterday:** total revenue, number of orders, average order value (with change vs. the day before)
- **Line chart:** daily revenue over the last 30 days
- **Bar chart:** revenue by product category
- **Filter:** region selectbox in the sidebar that updates all KPIs and charts

## Data

`orders.csv` contains AI-generated dummy data (more than 1,500 order lines, 60 days, 4 regions, 5 categories).
It was created with `generate_data.py`. The app shifts the dates so that the last day in the file is always "yesterday".

## Run locally

```bash
pip install -r requirements.txt
python generate_data.py   # optional: regenerate orders.csv
streamlit run app.py
```

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard |
| `generate_data.py` | Dummy data generator |
| `orders.csv` | Generated dummy data |
| `requirements.txt` | Python dependencies (needed for Streamlit Community Cloud) |
