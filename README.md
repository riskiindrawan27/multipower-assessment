# Multi Power Aditama – Data Platform Engineer Assessment

This repository contains a fully reproducible solution for the **Data Platform Engineer Assessment**.

It covers:

- **Part A – Analytical & Scripting**
  - Top movers
  - Restocking needs
  - Lost sales analysis
  - Supply chain optimization
- **Part B – Pipeline & Infrastructure**
  - Dockerised PostgreSQL
  - ETL scripts to load 4 CSV files
  - Verification + analysis helpers

## 1. Project Structure

```text
.
├── docker-compose.yml        # PostgreSQL with persistent volume
├── db
│   └── init.sql              # Schema (tables for sales, inventory, transfers, interchange)
├── data                      # Assessment datasets (CSV)
│   ├── sales.csv
│   ├── inventory.csv
│   ├── transfers.csv
│   └── interchange.csv
├── scripts
│   ├── load_data.py          # ETL loader: CSV -> PostgreSQL
│   ├── verify_data.py        # Simple row-count verification
│   ├── analysis.sql          # Pure SQL answering Part A
│   └── analysis.py           # Python helper that runs the SQL and prints results
├── requirements.txt
└── README.md
```

## 2. Prerequisites

- Docker & Docker Compose
- Python 3.10+ (only if you want to run the Python scripts locally, outside Docker)

## 3. Start PostgreSQL (Docker)

From the repository root:

```bash
docker compose up -d
```

This will start a PostgreSQL 15 container named `multipower-postgres` with:

- Database: `multipowerdb`
- User: `multipower`
- Password: `multipower`
- Port: `5433`

The schema and tables are created automatically from `db/init.sql` on the first run.

## 4. Install Python Dependencies (Local)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 5. Load the Data (ETL)

Make sure the CSVs are in the `data/` folder (they are included by default). Then run:

```bash
python scripts/load_data.py
```

The script will:

- Connect to the PostgreSQL database
- Load:
  - `sales.csv`  -> `sales` table
  - `inventory.csv` -> `inventory` table
  - `transfers.csv` -> `transfers` table
  - `interchange.csv` -> `interchange` table

## 6. Verify the Load

```bash
python scripts/verify_data.py
```

Expected output (row counts may vary slightly depending on dataset version):

```text
sales: <N> rows
inventory: <N> rows
transfers: <N> rows
interchange: <N> rows
```

## 7. Run Part A Analytics

### Option A – Pure SQL

Connect to the database using any SQL client (psql, DBeaver, DataGrip, etc.) and run:

```sql
\i scripts/analysis.sql
```

The file contains four sections:

1. **Top Movers** – top 10 fastest-moving parts (highest quantity sold).
2. **Restocking Needs** – inventory rows where `stock_on_hand < min_stock`.
3. **Lost Sales Analysis** – transactions where the requested part is out of stock, but a valid alternate part exists in the same branch and has inventory available, yet has not been sold in that branch.
4. **Supply Chain Optimization** – identifies which branch holds the largest excess stock for the single highest-demand part in the company.

### Option B – Python Helper

```bash
python scripts/analysis.py
```

This will execute the same queries via SQLAlchemy and print the top rows using Markdown-style tables.

## 8. Environment Variables (Optional)

By default, the scripts assume:

- `POSTGRES_USER=multipower`
- `POSTGRES_PASSWORD=multipower`
- `POSTGRES_DB=multipowerdb`
- `POSTGRES_HOST=localhost`
- `POSTGRES_PORT=5433`

You can override these by exporting environment variables before running the scripts.

## 9. Notes

- All financial values (e.g., `unit_price`) are in **USD**, as stated in the assessment.
- Branches are treated as **autonomous** (no cross-branch fulfilment) except when explicitly analysing transfers or optimisation scenarios.
- The schema is intentionally simple and can be extended into a dimensional/star schema if needed for BI/analytics tools.

## 10. Bonus: Star Schema & Metabase Dashboard

### 10.1 Build the Star Schema

After loading the base tables, populate the dimensional model and fact table:

```bash
python scripts/build_star_schema.py
```

This script:

- Truncates / reloads `dim_branch`, `dim_product`, `dim_customer`, `dim_date`, and `fact_sales`.
- Builds dimensions from the base operational tables.
- Populates `fact_sales` with surrogate keys and revenue.

Key tables:

- `dim_branch(branch_key, branch_name)`
- `dim_product(product_key, part_number, part_name, category)`
- `dim_customer(customer_key, customer_name)`
- `dim_date(date_key, year, month, day)`
- `fact_sales(sale_id, branch_key, product_key, customer_key, date_key, qty, revenue)`

### 10.2 Metabase Dashboard (Optional Bonus)

The `docker-compose.yml` already includes a **Metabase** service.

Start everything:

```bash
docker compose up -d
```

Access Metabase at: <http://localhost:3000>

1. Complete the initial Metabase setup (email/password).
2. Add PostgreSQL as a data source:
   - Host: `multipower-postgres`
   - Port: `5432`
   - DB name: `multipowerdb`
   - User: `multipower`
   - Password: `multipower`
3. Create a dashboard with cards for:
   - Top 10 fastest-moving parts (from `fact_sales`).
   - Restocking needs (from `inventory` or a future `fact_inventory`).
   - Lost sales where alternates exist (custom SQL).
   - Branch with most excess stock for the highest-demand part (custom SQL).

An example dashboard export is provided in:

```text
dashboard/metabase_dashboard.json
```

You can import / adapt this when configuring Metabase.
