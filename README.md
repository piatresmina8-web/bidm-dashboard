# 📊 Superstore Executive BI Dashboard

Interactive BI dashboard built with **Streamlit + Plotly** for the BIDM course (Assignment 3).

🔗 **Live app:** https://piatres-superstore-dashboard.streamlit.app/  <!-- TODO: paste your link -->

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

1. **Cap deep discounts at around 30%.** Orders discounted 30% or more run at a
   -37.3% profit margin, versus 21.8% for lighter discounts. The discount vs margin
   scatter shows margin falling steadily as discounts rise, with the trendline
   crossing zero near a 30-35% discount. Introduce a manager-approval rule above
   the cap and track average discount as a weekly KPI.

2. **Fix or phase out the loss-making furniture and supplies lines.** Three
   sub-categories lose money: Tables (-17.7K USD, the worst), Bookcases and Supplies.
   Tables and Bookcases are also sold at above-average discounts. Raise their
   prices, stop discounting them, renegotiate supplier costs, and drop the
   weakest products if margins do not recover.

3. **Double down on Technology and prepare early for the Nov-Dec peak.**
   Technology holds the highest-margin sub-categories (Copiers is the most
   profitable at 55.6K USD, followed by Phones and Accessories). Sales also peak
   every November-December. Prioritise stock and marketing for these products
   ahead of Q4, since discounts there protect margin better than in Furniture.

## Tech
Python · Streamlit · Plotly · Pandas · Statsmodels
