import glob
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "skincare.db")
DATA_DIR = os.path.join(BASE_DIR, "data")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _find_column(columns: list[str], candidates: list[str]) -> str | None:
    lowered = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        if cand in lowered:
            return lowered[cand]
    for col in columns:
        low = col.lower()
        if any(cand in low for cand in candidates):
            return col
    return None


def _parse_price(val) -> float:
    if pd.isna(val):
        return 0.0
    cleaned = "".join(ch for ch in str(val) if ch.isdigit() or ch == ".")
    try:
        return round(float(cleaned), 2) if cleaned else 0.0
    except ValueError:
        return 0.0


def init_db(seed_limit: int = 6) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS skincare_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_type TEXT NOT NULL,
            price REAL NOT NULL,
            ingredients TEXT NOT NULL
        )
        """
    )
    conn.commit()

    cursor.execute("SELECT COUNT(*) AS cnt FROM skincare_products")
    count = cursor.fetchone()["cnt"]

    if count == 0:
        csv_files = glob.glob(os.path.join(DATA_DIR, "*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV file found in {DATA_DIR}.")

        df = pd.read_csv(csv_files[0]).head(seed_limit)
        cols = list(df.columns)

        name_col = _find_column(cols, ["product_name", "name", "product", "title"])
        type_col = _find_column(cols, ["product_type", "type", "category", "label"])
        price_col = _find_column(cols, ["price", "cost", "amount"])
        ing_col = _find_column(cols, ["ingredients", "clean_ingreds", "ingredient_list"])

        rows_to_insert = []
        for idx, row in df.iterrows():
            p_name = (
                str(row[name_col]).strip()
                if name_col and pd.notna(row[name_col])
                else f"Sample Skincare Product {idx + 1}"
            )
            p_type = (
                str(row[type_col]).strip()
                if type_col and pd.notna(row[type_col])
                else "Skincare"
            )
            p_price = _parse_price(row[price_col]) if price_col else 15.0
            p_ing = (
                str(row[ing_col]).strip()
                if ing_col and pd.notna(row[ing_col])
                else "Aqua, Glycerin"
            )
            rows_to_insert.append((p_name, p_type, p_price, p_ing))

        cursor.executemany(
            """
            INSERT INTO skincare_products (product_name, product_type, price, ingredients)
            VALUES (?, ?, ?, ?)
            """,
            rows_to_insert,
        )
        conn.commit()

    conn.close()


if __name__ == "__main__":
    init_db(seed_limit=6)
    print("SQLite database ready at:", DB_PATH)
