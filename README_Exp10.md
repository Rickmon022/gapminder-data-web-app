# Gapminder World Development Explorer

Interactive Streamlit dashboard for the Gapminder dataset (1952–2007).

## Files
- `app.py` — Streamlit application
- `exp10_gapminder.csv` — dataset
- `requirements.txt` — dependencies

## Run locally
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Keep `app.py`, `exp10_gapminder.csv`, and `requirements.txt` in the same directory.

## Features
- Continent multi-select, year selector, and country search
- KPI cards: country count, average life expectancy, total population, median GDP per capita
- GDP vs life expectancy bubble chart (logarithmic GDP axis)
- Country trend lines for life expectancy, GDP per capita, and population
- Top-N country ranking
- Filtered data table and CSV download
- Additional tables for selected report questions

## Deploy
Push these files to a public GitHub repository, then create a new app in Streamlit Community Cloud and select `app.py` as the entry point.
