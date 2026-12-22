# NYC Airbnb Analytics – Streamlit App

## Run locally (Windows)
1. Install Python 3.10+.
2. Open this folder in VS Code.
3. In the terminal run:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```

The app includes three tabs, KPI cards, interactive Plotly charts, and filters for neighbourhood group, room type, and price.

## Public deployment
Push `app.py`, `requirements.txt`, `README.md`, and `nyc_airbnb_cleaned.csv` to a GitHub repository. In Streamlit Community Cloud, create a new app, select that repository, and choose `app.py` as the entry point. The CSV must remain in the repository root beside `app.py`.
