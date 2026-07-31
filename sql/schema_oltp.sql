-- ============================================================================
-- PHARMA SALES ANALYTICS PIPELINE - OLTP SCHEMA (3NF)
-- ============================================================================
-- Operational Database Schema designed in Third Normal Form (3NF).
-- Optimized for transactional integrity (ACID) and normalized entity storage.
-- ============================================================================

DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS sales_reps CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS territories CASCADE;

-- 1. TERRITORIES
CREATE TABLE territories (
    territory_id SERIAL PRIMARY KEY,
    territory_name VARCHAR(100) NOT NULL UNIQUE,
    region VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. SALES REPS
CREATE TABLE sales_reps (
    rep_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    hire_date DATE NOT NULL,
    territory_id INT NOT NULL REFERENCES territories(territory_id) ON DELETE RESTRICT
);

-- 3. PRODUCTS
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    unit_cost NUMERIC(10, 2) NOT NULL CHECK (unit_cost >= 0),
    list_price NUMERIC(10, 2) NOT NULL CHECK (list_price >= unit_cost)
);

-- 4. CUSTOMERS (Doctors / Pharmacies / Hospitals)
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(120) NOT NULL,
    customer_type VARCHAR(50) NOT NULL CHECK (customer_type IN ('Doctor', 'Retail Pharmacy', 'Hospital', 'Clinic')),
    address VARCHAR(200),
    territory_id INT NOT NULL REFERENCES territories(territory_id) ON DELETE RESTRICT
);

-- 5. ORDERS / TRANSACTIONS
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id INT NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    rep_id INT NOT NULL REFERENCES sales_reps(rep_id) ON DELETE CASCADE,
    territory_id INT NOT NULL REFERENCES territories(territory_id) ON DELETE CASCADE,
    product_id INT NOT NULL REFERENCES products(product_id) ON DELETE CASCADE,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR OLTP PERFORMANCE AND ETL EXTRACTION OPTIMIZATION
-- ============================================================================

-- Index 1: Accelerates date-filtered ETL incremental extractions and reporting
CREATE INDEX idx_orders_order_date ON orders(order_date);

-- Index 2: Accelerates composite aggregations by product and sales rep
CREATE INDEX idx_orders_product_rep ON orders(product_id, rep_id);

-- Index 3: Accelerates customer lookup joins
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
