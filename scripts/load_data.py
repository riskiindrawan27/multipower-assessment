import os
import pandas as pd
from sqlalchemy import create_engine


def get_db_url() -> str:
    user = os.getenv("POSTGRES_USER", "multipower")
    password = os.getenv("POSTGRES_PASSWORD", "multipower")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    db = os.getenv("POSTGRES_DB", "multipowerdb")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def transform_dataframe(table: str, df: pd.DataFrame) -> pd.DataFrame:
    """Apply light transformations per table (e.g., parse dates)."""
    if table == "sales" and "sale_date" in df.columns:
        df["sale_date"] = pd.to_datetime(df["sale_date"], dayfirst=False, infer_datetime_format=True).dt.date
    if table == "transfers" and "transfer_date" in df.columns:
        df["transfer_date"] = pd.to_datetime(df["transfer_date"], dayfirst=False, infer_datetime_format=True).dt.date
    return df


def load_table(engine, table_name: str, csv_path: str) -> None:
    print(f"Loading {table_name} from {csv_path} ...")
    df = pd.read_csv(csv_path)
    df = transform_dataframe(table_name, df)
    df.to_sql(table_name, engine, if_exists="append", index=False)
    print(f"Loaded {len(df)} rows into {table_name}.")


def main() -> None:
    db_url = get_db_url()
    print(f"Connecting to database: {db_url}")
    engine = create_engine(db_url)

    base_data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

    mapping = {
        "sales": "sales.csv",
        "inventory": "inventory.csv",
        "transfers": "transfers.csv",
        "interchange": "interchange.csv",
    }

    for table, filename in mapping.items():
        csv_path = os.path.join(base_data_dir, filename)
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV file for table '{table}' not found at {csv_path}")
        load_table(engine, table, csv_path)

    print("ETL completed successfully.")


if __name__ == "__main__":
    main()
