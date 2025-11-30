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

    with engine.begin() as conn:
        # Truncate dimensions & fact for idempotent runs
        conn.execute(text("TRUNCATE fact_sales RESTART IDENTITY"))
        conn.execute(text("TRUNCATE dim_branch RESTART IDENTITY CASCADE"))
        conn.execute(text("TRUNCATE dim_product RESTART IDENTITY CASCADE"))
        conn.execute(text("TRUNCATE dim_customer RESTART IDENTITY CASCADE"))
        conn.execute(text("TRUNCATE dim_date RESTART IDENTITY CASCADE"))

        # dim_branch from all branch sources
        conn.execute(text("""INSERT INTO dim_branch (branch_name)
SELECT DISTINCT branch_name
FROM (
    SELECT branch AS branch_name FROM sales
    UNION
    SELECT branch AS branch_name FROM inventory
    UNION
    SELECT from_branch AS branch_name FROM transfers
    UNION
    SELECT to_branch AS branch_name FROM transfers
) b
WHERE branch_name IS NOT NULL
ORDER BY branch_name;
"""))

        # dim_product from inventory & sales
        conn.execute(text("""INSERT INTO dim_product (part_number, part_name, category)
SELECT DISTINCT part_number, part_name, category
FROM (
    SELECT part_number, part_name, category FROM inventory
    UNION
    SELECT part_number, part_name, category FROM sales
) p
WHERE part_number IS NOT NULL
ORDER BY part_number;
"""))

        # dim_customer from sales
        conn.execute(text("""INSERT INTO dim_customer (customer_name)
SELECT DISTINCT customer
FROM sales
WHERE customer IS NOT NULL
ORDER BY customer;
"""))

        # dim_date from sales date range
        conn.execute(text("""WITH bounds AS (
    SELECT MIN(sale_date)::date AS min_date,
           MAX(sale_date)::date AS max_date
    FROM sales
),
dates AS (
    SELECT generate_series(min_date, max_date, interval '1 day')::date AS d
    FROM bounds
)
INSERT INTO dim_date (date_key, year, month, day)
SELECT d AS date_key,
       EXTRACT(YEAR FROM d)::int,
       EXTRACT(MONTH FROM d)::int,
       EXTRACT(DAY FROM d)::int
FROM dates
ORDER BY d;
"""))

        # fact_sales
        conn.execute(text("""INSERT INTO fact_sales (
    sale_id,
    branch_key,
    product_key,
    customer_key,
    date_key,
    qty,
    revenue
)
SELECT
    s.sale_id,
    b.branch_key,
    p.product_key,
    c.customer_key,
    s.sale_date::date AS date_key,
    s.qty,
    s.qty * s.unit_price AS revenue
FROM sales s
JOIN dim_branch   b ON b.branch_name = s.branch
JOIN dim_product  p ON p.part_number = s.part_number
JOIN dim_customer c ON c.customer_name = s.customer
JOIN dim_date     d ON d.date_key = s.sale_date::date;
"""))

    print("Star schema population completed successfully.")


if __name__ == "__main__":
    main()
