# Careem Food Growth Auto-Analyst

A Streamlit prototype tailored to the Growth Manager role for Careem Food in Dubai/UAE.

## What it demonstrates

- bottom-up growth planning
- performance tracking against plan
- MAU, OPU, ARPU, GMV, Revenue, CAC and LTV analysis
- lifecycle and retention insights
- restaurant supply and operational diagnostics
- prioritized cross-functional actions
- executive reporting
- PDF and PowerPoint exports

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy publicly

1. Create a GitHub repository.
2. Upload `app.py`, `requirements.txt`, and `careem_food_sample_kpis.csv`.
3. Open Streamlit Community Cloud.
4. Create a new app from the GitHub repository.
5. Set the main file path to `app.py`.
6. Deploy and copy the public URL into the application form.

## Dataset

The prototype uses a self-created dummy Careem Food-style KPI dataset.

Public data inspiration:
https://www.kaggle.com/datasets

No confidential or proprietary Careem data is used.

## 100-word summary

Careem Food Growth Auto-Analyst converts raw growth, commercial, and operational KPIs into executive-ready insights and prioritized actions. It is tailored to the Dubai/UAE Food growth agenda and analyses metrics such as GMV, revenue, MAU, OPU, ARPU, CAC, LTV, conversion, retention, restaurant supply, delivery time, and cancellations. The tool highlights material changes, identifies likely root causes, and recommends cross-functional actions across acquisition, lifecycle, product, commercial, supply, and operations. Users can edit or upload KPI data, review dashboards and insights, and export PDF or PowerPoint briefs. Future versions can connect to BigQuery, SQL, Looker, and LLMs.
