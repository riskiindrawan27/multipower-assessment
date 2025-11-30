import os
from sqlalchemy import create_engine, text


def get_db_url() -> str:
    user = os.getenv("POSTGRES_USER", "multipower")
    password = os.getenv("POSTGRES_PASSWORD", "multipower")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    db = os.getenv("POSTGRES_DB", "multipowerdb")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def main() -> None:
    engine = create_engine(get_db_url())
    tables = ["sales", "inventory", "transfers", "interchange"]

    with engine.connect() as conn:
        for t in tables:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {t}"))
            count = result.scalar_one()
            print(f"{t}: {count} rows")


if __name__ == "__main__":
    main()
