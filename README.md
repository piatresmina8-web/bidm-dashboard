# 📊 Superstore Executive BI Dashboard

Interactive BI dashboard built with **Streamlit + Plotly** for the BIDM course (Assignment 3).

🔗 **Live app:** https://YOUR-APP-NAME.streamlit.app  <!-- TODO: paste your link -->

## Screenshots
![KPIs](screenshots/KPIs.png)
![Monthly Sales](screenshots/monthely_sales.png)
![Profit Comparison](screenshots/profit_comparison.png)
![Drilldown](screenshots/drilldown.png)

## Dataset
Superstore Sales (Kaggle): https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
~9.9K orders, 2014-2017: Sales, Profit, Discount, Region, Category, Segment...

## Features
- 4 sidebar filters (Year, Region, Category, Segment) with empty-state handling
- 5 KPI cards with YoY deltas / target / benchmark
- 4 interactive Plotly visuals: dual-axis trend, comparison, discount-vs-margin scatter, drilldown treemap
- Automated insight callout + filtered CSV download

## Run locally
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## 3 Business Recommendations
<!-- TODO: fill after exploring YOUR dashboard (use real numbers) -->
1. ...
2. ...
3. ...

## Tech
Python · Streamlit · Plotly · Pandas · Statsmodels
