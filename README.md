# Skincare Products API & Data Analysis Project

A three-tier Data Science project using **SQLite**, **FastAPI**, and a **Jupyter Notebook** HTTP client (`requests` and `pandas`) built around `data/skincare_products_clean.csv`.

## Setup & Run Instructions

1. Activate virtual environment: `source .venv/bin/activate`
2. Initialize SQLite database: `python database.py`
3. Start FastAPI server: `uvicorn app:app --host 127.0.0.1 --port 8000`
4. Open `skincare_api_project.ipynb` in VS Code with kernel `Python (skincare-api)`, run all cells, and save with `Cmd + S`.
