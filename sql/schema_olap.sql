-- ============================================================================
-- PHARMA SALES ANALYTICS PIPELINE - OLAP STAR SCHEMA
-- ============================================================================
-- Analytical Data Warehouse Schema optimized for OLAP querying, aggregations,
-- and Power BI / Tableau reporting.
-- ============================================================================

DROP TABLE IF EXISTS olap_fact_sales CASCADE;
DROP TABLE IF EXISTS olap_dim_date CASCADE;
DROP TABLE IF EXISTS olap_dim_rep CASCADE;
DROP TABLE IF EXISTS olap_dim_territory CASCADE;
DROP TABLE IF EXISTS olap_dim_product CASCADE;

-- 1. DIMENSION: DATE
CREATE TABLE olap_dim_date (
    date_key INT PRIMARY KEY,              -- Format: YYYYMMDD (e.g., 20250115)
    full_date DATE NOT NULL UNIQUE,
    day_of_week INT NOT NULL,              -- 1 (Monday) to 7 (Sunday)
    day_name VARCHAR(10) NOT NULL,
    month INT NOT NULL,                    -- 1 to 12
    month_name VARCHAR(10) NOT NULL,
    quarter INT NOT NULL,                  -- 1 to 4
    quarter_name VARCHAR(5) NOT NULL,      -- e.g., 'Q1'
    year INT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

-- 2. DIMENSION: SALES REP (Denormalized with Territory attributes)
CREATE TABLE olap_dim_rep (
    rep_id INT PRIMARY KEY,
    rep_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    hire_date DATE NOT NULL,
    territory_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL
);

-- 3. DIMENSION: TERRITORY
CREATE TABLE olap_dim_territory (
    territory_id INT PRIMARY KEY,
    territory_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL
);

-- 4. DIMENSION: PRODUCT
CREATE TABLE olap_dim_product (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_cost NUMERIC(10, 2) NOT NULL,
    list_price NUMERIC(10, 2) NOT NULL
);

-- 5. FACT TABLE: FACT SALES
CREATE TABLE olap_fact_sales (
    sales_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL,                 -- Degenerate dimension (original transaction reference)
    date_key INT NOT NULL REFERENCES olap_dim_date(date_key),
    rep_id INT NOT NULL REFERENCES olap_dim_rep(rep_id),
    territory_id INT NOT NULL REFERENCES olap_dim_territory(territory_id),
    product_id INT NOT NULL REFERENCES olap_dim_product(product_id),
    customer_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL,
    total_revenue NUMERIC(12, 2) NOT NULL
);

-- Indexes for dimensional query optimization
CREATE INDEX idx_olap_fact_date ON olap_fact_sales(date_key);
CREATE INDEX idx_olap_fact_rep ON olap_fact_sales(rep_id);
CREATE INDEX idx_olap_fact_territory ON olap_fact_sales(territory_id);
CREATE INDEX idx_olap_fact_product ON olap_fact_sales(product_id);
