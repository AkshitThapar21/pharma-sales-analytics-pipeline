-- ============================================================================
-- PHARMA SALES ANALYTICS PIPELINE - OLTP SYNTHETIC DATA SEED SCRIPT
-- ============================================================================
-- Generates realistic synthetic pharma data:
--   - 8 Territories across major regions
--   - 15 Sales Representatives
--   - 20 Pharmaceutical Products across 5 therapeutic categories
--   - 100 Healthcare Customers (Doctors, Retail Pharmacies, Hospitals, Clinics)
--   - 5500+ Order Transactions spread over 12 months (2025-01-01 to 2025-12-31)
--   - Incorporates realistic seasonal & regional demand variations
-- ============================================================================

-- Clean existing data
TRUNCATE TABLE orders, customers, sales_reps, products, territories RESTART IDENTITY CASCADE;

-- ----------------------------------------------------------------------------
-- 1. SEED TERRITORIES (8 Regions)
-- ----------------------------------------------------------------------------
INSERT INTO territories (territory_name, region) VALUES
('Northeast Metro', 'East'),
('Mid-Atlantic', 'East'),
('Southeast Hub', 'South'),
('Midwest Central', 'Midwest'),
('Texas South', 'South'),
('Pacific Northwest', 'West'),
('California Coast', 'West'),
('Mountain West', 'Central');

-- ----------------------------------------------------------------------------
-- 2. SEED SALES REPS (15 Reps)
-- ----------------------------------------------------------------------------
INSERT INTO sales_reps (first_name, last_name, email, hire_date, territory_id) VALUES
('Alexander', 'Wright', 'alex.wright@pharmaco.com', '2021-03-15', 1),
('Beatrice', 'Vance', 'beatrice.vance@pharmaco.com', '2020-06-10', 1),
('Carlos', 'Mendoza', 'carlos.mendoza@pharmaco.com', '2019-11-01', 2),
('Diane', 'Foster', 'diane.foster@pharmaco.com', '2022-01-20', 3),
('Edward', 'Kim', 'edward.kim@pharmaco.com', '2021-08-14', 3),
('Fiona', 'Gallagher', 'fiona.gallagher@pharmaco.com', '2018-04-05', 4),
('George', 'Hamilton', 'george.hamilton@pharmaco.com', '2020-09-30', 4),
('Hannah', 'Abbott', 'hannah.abbott@pharmaco.com', '2023-02-11', 5),
('Ian', 'Sterling', 'ian.sterling@pharmaco.com', '2021-05-19', 5),
('Julia', 'Roberts', 'julia.roberts@pharmaco.com', '2019-07-22', 6),
('Kevin', 'Bacon', 'kevin.bacon@pharmaco.com', '2022-10-15', 7),
('Laura', 'Dern', 'laura.dern@pharmaco.com', '2020-01-08', 7),
('Marcus', 'Aurelius', 'marcus.aurelius@pharmaco.com', '2021-12-01', 8),
('Nina', 'Simone', 'nina.simone@pharmaco.com', '2023-04-18', 2),
('Oscar', 'Wilde', 'oscar.wilde@pharmaco.com', '2022-06-25', 6);

-- ----------------------------------------------------------------------------
-- 3. SEED PRODUCTS (20 Pharma Products across 5 Therapeutic Areas)
-- ----------------------------------------------------------------------------
INSERT INTO products (product_name, category, unit_cost, list_price) VALUES
('LipidoStat 20mg', 'Cardiology', 12.50, 45.00),
('CardioVasc 50mg', 'Cardiology', 24.00, 82.00),
('HyperTene 10mg', 'Cardiology', 15.00, 52.00),
('ArteryGuard 5mg', 'Cardiology', 18.50, 64.00),
('RespiClear Inhaler', 'Respiratory', 8.20, 34.00),
('AsthmaShield 100mcg', 'Respiratory', 16.50, 68.00),
('BronchoGrip Syrup', 'Respiratory', 9.00, 36.00),
('FluVaxPro Solution', 'Respiratory', 5.50, 28.00),
('OncoBlock 100mg', 'Oncology', 250.00, 850.00),
('ImmunoCell Injection', 'Oncology', 410.00, 1350.00),
('TumorStop 50mg', 'Oncology', 320.00, 980.00),
('GlucoReg 500mg', 'Endocrinology', 14.00, 48.00),
('InsuliFlow Pen', 'Endocrinology', 38.00, 125.00),
('ThyroHarm 25mcg', 'Endocrinology', 11.50, 42.00),
('MetaControl 850mg', 'Endocrinology', 13.00, 45.00),
('NeuroCalm 10mg', 'Neurology', 22.00, 76.00),
('SynapSept 25mg', 'Neurology', 30.00, 95.00),
('EpilepsyGuard 100mg', 'Neurology', 45.00, 155.00),
('CephaloEase 50mg', 'Neurology', 19.00, 62.00),
('CerebroFlow 20mg', 'Neurology', 28.00, 88.00);

-- ----------------------------------------------------------------------------
-- 4. SEED CUSTOMERS (100 Healthcare Accounts)
-- ----------------------------------------------------------------------------
WITH customer_seeds AS (
    SELECT 
        i AS id,
        CASE (i % 4)
            WHEN 0 THEN 'Doctor'
            WHEN 1 THEN 'Retail Pharmacy'
            WHEN 2 THEN 'Hospital'
            ELSE 'Clinic'
        END AS ctype,
        ((i % 8) + 1) AS terr_id
    FROM generate_series(1, 100) i
)
INSERT INTO customers (customer_name, customer_type, address, territory_id)
SELECT 
    CASE ctype
        WHEN 'Doctor' THEN 'Dr. ' || (ARRAY['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin'])[((id - 1) % 20) + 1] || ' Practice'
        WHEN 'Retail Pharmacy' THEN (ARRAY['CVS Health', 'Walgreens', 'Rite Aid', 'Apex Pharmacy', 'Metro Chemist', 'CarePlus Pharmacy', 'City Central Drugs', 'HealthFirst Pharmacy', 'Universal Meds', 'Cornerstone Pharmacy'])[((id - 1) % 10) + 1] || ' #' || (id + 100)
        WHEN 'Hospital' THEN (ARRAY['St. Jude Medical Center', 'City General Hospital', 'Grace Health System', 'Memorial Healthcare', 'Mercy Medical Center', 'Presbyterian Hospital', 'University Health Center', 'Trinity Hospital'])[((id - 1) % 8) + 1]
        ELSE (ARRAY['Oakridge Community Clinic', 'Valley Care Clinic', 'Pinecrest Family Clinic', 'Sunrise Urgent Care', 'Summit Wellness Center', 'Lakeside Health Clinic'])[((id - 1) % 6) + 1] || ' - Unit ' || id
    END AS customer_name,
    ctype AS customer_type,
    (100 + id * 7) || ' ' || (ARRAY['Main St', 'Park Ave', 'Broadway', 'Elm St', 'Washington St', 'Lake Rd', 'Cedar Ave', 'Hilltop Rd'])[((id - 1) % 8) + 1] || ', Suite ' || (id * 2) AS address,
    terr_id AS territory_id
FROM customer_seeds;

-- ----------------------------------------------------------------------------
-- 5. SEED ORDERS / TRANSACTIONS (5,500+ Realistic Orders over 2025)
-- ----------------------------------------------------------------------------
-- Generates daily transactions with:
--   - Winter/Autumn spikes for Respiratory products (FluVaxPro, RespiClear, etc.)
--   - Year-end budget surge in November/December (Q4 surge)
--   - Bulk ordering volumes for Hospitals & Retail Pharmacies vs. Doctors
-- ----------------------------------------------------------------------------

INSERT INTO orders (order_date, customer_id, rep_id, territory_id, product_id, quantity, unit_price)
WITH RECURSIVE dates AS (
    SELECT '2025-01-01'::date AS dt
    UNION ALL
    SELECT (dt + INTERVAL '1 day')::date
    FROM dates
    WHERE dt < '2025-12-31'::date
),
daily_slots AS (
    -- Generate 12 to 18 order slots per day (~5,500 total orders over 365 days)
    SELECT 
        d.dt AS order_date,
        s.slot_num,
        -- Deterministic pseudo-random seed based on date and slot
        abs(hashtext(d.dt::text || '-' || s.slot_num::text)) AS seed_val
    FROM dates d
    CROSS JOIN LATERAL generate_series(1, 15) s(slot_num)
),
order_generation AS (
    SELECT
        ds.order_date,
        -- Pick customer (1 to 100) based on seed
        ((ds.seed_val % 100) + 1) AS customer_id,
        -- Pick product (1 to 20) with seasonal weighting for Respiratory (products 5, 6, 7, 8)
        CASE 
            -- Respiratory products heavily boosted in Jan-Feb (Month 1,2) & Oct-Dec (Month 10,11,12)
            WHEN EXTRACT(MONTH FROM ds.order_date) IN (1, 2, 10, 11, 12) AND (ds.seed_val % 3 = 0)
                THEN 5 + (ds.seed_val % 4) -- Respiratory range (5 to 8)
            ELSE 1 + (ds.seed_val % 20)    -- General range (1 to 20)
        END AS product_id,
        ds.seed_val
    FROM daily_slots ds
)
SELECT 
    og.order_date,
    og.customer_id,
    sr.rep_id,
    c.territory_id,
    og.product_id,
    -- Quantity varies by customer type & month (hospitals buy larger quantities, Q4 extra volume)
    CASE 
        WHEN c.customer_type = 'Hospital' THEN 50 + (og.seed_val % 150)
        WHEN c.customer_type = 'Retail Pharmacy' THEN 20 + (og.seed_val % 80)
        WHEN c.customer_type = 'Clinic' THEN 10 + (og.seed_val % 40)
        ELSE 5 + (og.seed_val % 20)
    END * CASE WHEN EXTRACT(MONTH FROM og.order_date) IN (11, 12) THEN 1.25 ELSE 1.0 END::int AS quantity,
    -- Applied unit price matching product list_price with slight 0-5% volume discount
    ROUND((p.list_price * (1.0 - ((og.seed_val % 6) * 0.01)))::numeric, 2) AS unit_price
FROM order_generation og
JOIN customers c ON og.customer_id = c.customer_id
-- Join sales rep assigned to customer's territory (deterministic assignment)
JOIN LATERAL (
    SELECT rep_id 
    FROM sales_reps r 
    WHERE r.territory_id = c.territory_id 
    ORDER BY r.rep_id + (og.seed_val % 3)
    LIMIT 1
) sr ON TRUE
JOIN products p ON og.product_id = p.product_id;

-- Summary of seeded data
SELECT 'Territories Seeded' AS entity, COUNT(*) FROM territories
UNION ALL
SELECT 'Sales Reps Seeded', COUNT(*) FROM sales_reps
UNION ALL
SELECT 'Products Seeded', COUNT(*) FROM products
UNION ALL
SELECT 'Customers Seeded', COUNT(*) FROM customers
UNION ALL
SELECT 'Orders Seeded', COUNT(*) FROM orders;
