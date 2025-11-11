# My Python App

## Overview
sales-dashboard

Sales Analytics Dashboard
=========================

This repository contains a Streamlit-based Sales Analytics Dashboard designed to ingest, clean, merge and analyze sales data from multiple CSV/XLSX files. It provides interactive visualizations, KPIs, and automated report generation (basic and AI-powered via Replicate).

Main features
-------------
- Multi-file upload (CSV, XLSX)
- Smart header mapping and consolidation
- Data cleaning (dates, numeric parsing, duplicate handling)
- Interactive filters (date range, region, category, salesperson)
- KPI cards and interactive Plotly charts
- Export filtered data as CSV or multi-sheet XLSX
- Basic report generator (TXT) and AI report generation via Replicate

Quick start
-----------
1. Create and activate a Python environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the Streamlit dashboard:

```powershell
streamlit run src\ui\sales_dashboard.py
```

3. Upload your sales CSV/XLSX files from the sidebar and explore the dashboard.

Author & License
----------------
Licensed to Mounir Arabi (see LICENSE file).

Notes
-----
- This app uses Replicate for optional AI report generation; provide your Replicate API token in the UI to enable that feature.

Contributing
------------
Contributions welcome via pull requests. Please include tests for new features and follow the repository coding style.