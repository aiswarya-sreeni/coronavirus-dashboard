# Coronavirus Forecasting Dashboard

An interactive dashboard built with Python and Plotly Dash that shows COVID-19 deaths and cases, with predictions, for countries and US states. Data runs through September 21, 2021.

![Dashboard screenshot](screenshot.png)

## Features

- Sortable tables for countries and US states; click a name to update the graphs
- Cumulative, daily and weekly graphs comparing actual and predicted values
- World and US maps coloured by deaths, cases or per-million rates
- Summary cards for worldwide totals and predictions

## Tools

Python, Dash, Streamlit, Plotly, pandas, Dash Bootstrap Components

## Live Demo

View the interactive Streamlit dashboard here: [Coronavirus Forecasting Dashboard](https://coronavirus-dashboard-ytby24dquvgn7fai3dn8em.streamlit.app/)

## How to run

```bash
pip install -r requirements.txt
python dashboard.py


Then open http://127.0.0.1:8050 in your browser.

To run the Streamlit version:

```bash
streamlit run streamlit_app.py
```

## Credits

Based on the Dunder Data course "Build an Interactive Data Analytics Dashboard with Python". I adjusted the grid layout so the data table extends to the full height of the dashboard.
