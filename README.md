# Economic Impact Analyzer — Streamlit App

**Live demo:** [Deploy to Streamlit Cloud — see instructions below]  
**Methodology:** Statistics Canada Input-Output Framework (Table 36-10-0594-01)

---

## What It Does

Interactive economic impact calculator for Canadian infrastructure investments.
Select a preset project or build a custom expenditure profile — the app
calculates direct, indirect, and induced impacts on GDP, employment, and
labour income in real time using Statistics Canada I-O multipliers.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud (Free)

1. Push this folder to a GitHub repo
2. Go to https://share.streamlit.io
3. Connect your GitHub repo
4. Set main file path: `app.py`
5. Click Deploy — live URL in ~2 minutes

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit UI — all pages and charts |
| `io_engine.py` | I-O calculation engine (reusable, framework-agnostic) |
| `requirements.txt` | Python dependencies |

## Data Source

Statistics Canada, Supply and Use Tables, Type B Multipliers  
Table 36-10-0594-01 (2019 reference year)  
https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3610059401
