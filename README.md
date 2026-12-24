# 🌙 Zippto Night Owl: Late-Night Delivery Profitability & A/B Test Analysis

## Project Overview
Zippto, a 10-minute grocery delivery app, launched midnight-to-4 AM delivery across 4 cities (Bengaluru, Mumbai, Gurugram, Hyderabad) on **28 September 2026** and ran a randomized free-delivery experiment.

This project answers **12 business questions** to settle the debate between **Finance (burning cash)** and **Growth (building a habit)** using cleaned transactional, cost, and experiment data over 16 weeks (340,249 raw rows).

## Live Deliverables
- **Live Dashboard:** [https://zippto-night-owl-analysis-fbdwtj8bpewngufyc42szj.streamlit.app]
- **Executive Report & CFO Memo:** [`zippto_night_owl_report.pdf`](./zippto_night_owl_report.pdf)
- **Analysis Workbook:** [`zippto_night_owl_analysis.xlsx`](./zippto_night_owl_analysis.xlsx)

## Key Findings
- **Delivered Orders (16 weeks, cleaned):** 316,981
- **Data Cleaning:** 102,224 UTC timestamps converted to IST; 3,702 duplicate `order_id` rows removed; city spellings standardized; test orders excluded.
- **Night vs. Day Unit Economics (Since Launch):**
  - **Share of Night Orders:** 16.89% (29,343 / 173,726)
  - **Contribution Margin / Order:** Night **-₹21.52** vs. Day **+₹97.17** (after ₹20.61L fixed night-store cost)
  - **Most Negative City:** Hyderabad (**-₹52.14/order**), followed by Gurugram (**-₹50.65/order**)
  - **AOV:** Night ₹475.08 vs. Day ₹575.30
  - **On-Time %:** Night 80.31% vs. Day 66.58%
  - **Refund Rate:** Night 2.72% vs. Day 1.81%
- **Habit & Experiment:**
  - **Night Repeat Rate:** 85.72% (7,687 / 8,968 customers placed 2+ night orders)
  - **Free Delivery A/B Lift:** **+14.85%** (0.7467 vs. 0.6501 night orders/assigned user)

## Repository Structure
- `app.py` — Interactive Streamlit dashboard
- `requirements.txt` — Python dependencies for Streamlit deployment
- `zippto_analysis.py` — Reproducible data cleaning & metrics script
- `zippto_queries.sql` — SQL queries answering the 12 business questions
- `zippto_night_owl_analysis.xlsx` — Summary workbook with charts
- `zippto_night_owl_report.pdf` — Final executive report & 1-page CFO memo

## How to Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
