# Sales & Inventory Performance Analytics

An end-to-end analytics portfolio project that transforms raw sales and
inventory transactions into business-ready insights using Python, SQL, Power
BI modeling, DAX, and an interactive web dashboard.

[**View the live interactive dashboard**](https://hrithik-analytics.github.io/sales-inventory-performance-analytics/)

![Dashboard preview](assets/dashboard-preview.png)

## Business problem

A computer retail business needs a reliable view of revenue, profitability,
product demand, and inventory risk. Manual reports make it difficult to
identify top-performing products, track monthly trends, and replenish stock at
the right time.

This project answers:

- Which products and categories generate the most revenue and profit?
- How do sales and margins change month by month?
- Which products have low stock or need immediate replenishment?
- How does performance vary by region and sales channel?
- Which products show signs of slow inventory movement?

## Project highlights

- Generated a realistic raw dataset with **780 rows** and documented data
  quality issues.
- Cleaned and validated **768 unique sales transactions** with Python.
- Built reusable KPI, product, category, and inventory analytics.
- Added MySQL schema design and six decision-focused SQL queries.
- Created Power BI star-schema guidance and ready-to-use DAX measures.
- Built a responsive interactive dashboard with region, category, and channel
  filters.
- Added automated tests for cleaning and KPI calculations.

## Repository structure

```text
.
|-- docs/                  # GitHub Pages interactive dashboard
|-- data/
|   |-- raw/               # Generated source transactions
|   |-- processed/         # Cleaned data and analytical outputs
|   `-- sales_inventory.db # SQLite analytical database
|-- powerbi/               # Model guide and DAX measures
|-- reports/               # Executive summary and data quality results
|-- scripts/               # Data generation and analysis pipeline
|-- sql/                   # MySQL schema and business queries
|-- src/                   # Reusable Python analytics functions
`-- tests/                 # Standard-library unit tests
```

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/generate_data.py
python scripts/analyze.py
python -m unittest discover -s tests -v
```

Open `docs/index.html` directly, or start a local server:

```bash
python -m http.server 8000 --directory docs
```

Then visit `http://localhost:8000`.

## Core KPIs

The pipeline calculates:

- Total revenue and profit
- Profit margin
- Units sold and order count
- Average order value
- Monthly revenue and profit trends
- Category and product contribution
- Inventory value and reorder status
- Inventory turnover proxy

See [reports/executive_summary.md](reports/executive_summary.md) for the
generated findings.

## Power BI implementation

Import `data/processed/clean_sales_inventory.csv` into Power BI. Follow
[powerbi/model_guide.md](powerbi/model_guide.md) to create the star schema and
use [powerbi/dax_measures.md](powerbi/dax_measures.md) for KPI measures.

## Data note

The data is synthetic and generated with a fixed random seed. It is designed
for portfolio demonstration and does not contain customer personal data.

## Author

**Hrithik S**  
[GitHub](https://github.com/hrithik-analytics) |
[LinkedIn](https://www.linkedin.com/in/hrithik-s2000)
