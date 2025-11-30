DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_branch CASCADE;

DROP TABLE IF EXISTS sales CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS transfers CASCADE;
DROP TABLE IF EXISTS interchange CASCADE;


CREATE TABLE sales (
    sale_id      INTEGER PRIMARY KEY,
    branch       VARCHAR(100),
    customer     VARCHAR(255),
    part_number  VARCHAR(50),
    part_name    VARCHAR(255),
    category     VARCHAR(50),
    qty          INTEGER,
    unit_price   NUMERIC(12,2),
    currency     VARCHAR(10),
    sale_date    DATE
);

CREATE TABLE inventory (
    branch         VARCHAR(100),
    part_number    VARCHAR(50),
    part_name      VARCHAR(255),
    category       VARCHAR(50),
    stock_on_hand  INTEGER,
    min_stock      INTEGER,
    uom            VARCHAR(20),
    PRIMARY KEY (branch, part_number)
);

CREATE TABLE transfers (
    transfer_id   INTEGER PRIMARY KEY,
    from_branch   VARCHAR(100),
    to_branch     VARCHAR(100),
    part_number   VARCHAR(50),
    qty           INTEGER,
    transfer_date DATE
);

CREATE TABLE interchange (
    part_number      VARCHAR(50),
    alt_part_number  VARCHAR(50),
    notes            TEXT,
    PRIMARY KEY (part_number, alt_part_number)
);

-- Build star schema dimensional tables -- 
CREATE TABLE dim_branch (
    branch_key  SERIAL PRIMARY KEY,
    branch_name VARCHAR(100) UNIQUE
);

CREATE TABLE dim_product (
    product_key  SERIAL PRIMARY KEY,
    part_number  VARCHAR(50) UNIQUE,
    part_name    VARCHAR(255),
    category     VARCHAR(50)
);

CREATE TABLE dim_customer (
    customer_key  SERIAL PRIMARY KEY,
    customer_name VARCHAR(255) UNIQUE
);

CREATE TABLE dim_date (
    date_key DATE PRIMARY KEY,
    year     INT,
    month    INT,
    day      INT
);

-- Build fact table --
CREATE TABLE fact_sales (
    sale_id       INTEGER PRIMARY KEY,
    branch_key    INT REFERENCES dim_branch(branch_key),
    product_key   INT REFERENCES dim_product(product_key),
    customer_key  INT REFERENCES dim_customer(customer_key),
    date_key      DATE REFERENCES dim_date(date_key),
    qty           INT,
    revenue       NUMERIC(14,2)
);
