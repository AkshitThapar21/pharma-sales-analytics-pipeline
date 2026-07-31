# 💊 Pharma Sales Analytics Pipeline

> **Portfolio Project** simulating a complete Pharmaceutical Sales Data Architecture — transitioning from an operational **OLTP System (3NF)** to an analytical **OLAP Star Schema** via a modular **Python ETL Pipeline**, complete with **Power BI CSV Exports**.

---

## 📌 Project Overview

In pharmaceutical sales, operational database systems process thousands of daily transactions across territories, medical reps, products, and healthcare accounts (doctors, pharmacies, hospitals). However, running analytical queries directly on transactional systems degrades write performance and requires complex multi-table joins.

This project demonstrates an enterprise-grade data architecture:
1. **OLTP Database (3NF)**: PostgreSQL schema designed for transaction processing with relational integrity.
2. **Synthetic Data Seeding**: Automated script generating ~15 reps, 8 territories, 20 pharmaceutical products, 100 customer accounts, and **5,500+ realistic transaction orders** over 12 months with seasonal and regional demand trends.
3. **Python ETL Pipeline**: Clean, modular ETL architecture (`Extract` $\rightarrow$ `Transform` $\rightarrow$ `Load`) powered by `pandas`, `SQLAlchemy`, and `python-dotenv`.
4. **OLAP Star Schema**: Analytical data warehouse model optimized for slice-and-dice business reporting.
5. **BI Export Readiness**: Automated CSV exports of all star schema tables for direct import into Power BI Desktop or Tableau.

---

## 🏗️ Architecture & Data Flow

```
+-----------------------------------------------------------------------+
|                           1. OLTP SYSTEM                              |
|   (3NF Normalized Operational Schema: Orders, Reps, Products, etc.)   |
+-----------------------------------------------------------------------+
                                   |
                                   v  [EXTRACT - src/extract.py]
                        +---------------------+
                        |  pandas DataFrames  |
                        +---------------------+
                                   |
                                   v  [TRANSFORM - src/transform.py]
+-----------------------------------------------------------------------+
|                        2. TRANSFORMATION STAGE                        |
|  - Date dimension generation (YYYYMMDD surrogate keys)               |
|  - Territory denormalization into dim_rep                             |
|  - Total revenue calculation (quantity * unit_price)                  |
+-----------------------------------------------------------------------+
                                   |
                                   v  [LOAD - src/load.py]
         +-------------------------+-------------------------+
         |                                                   |
         v                                                   v
+-----------------------------------+               +-------------------+
|        3. OLAP STAR SCHEMA        |               |   4. BI EXPORTS   |
|   (olap_dim_*, olap_fact_sales)   |               |   (output/csv/)   |
+-----------------------------------+               +-------------------+
```

---

## 📊 OLTP vs. OLAP: Design Comparison

| Dimension | OLTP System (Operational) | OLAP System (Analytical) |
| :--- | :--- | :--- |
| **Primary Purpose** | Fast transactional writes (orders, inventory updates) | Complex analytical reporting & business intelligence |
| **Data Structure** | Normalized **Third Normal Form (3NF)** | Denormalized **Star Schema** |
| **Key Objectives** | Avoid data redundancy, ensure ACID compliance | Optimize query performance, simplify SQL joins |
| **Typical Users** | Front-line sales reps, order management apps | Data analysts, BI developers, executive leadership |
| **Indexing Strategy** | Focused on primary/foreign keys and date filters | Focused on dimension surrogate keys & aggregations |

---

## 🛠️ Data Model Details

### 1. OLTP Schema (3NF)
- `territories`: Regional hierarchy (`territory_id`, `territory_name`, `region`).
- `sales_reps`: Assigned sales team (`rep_id`, `first_name`, `last_name`, `email`, `hire_date`, `territory_id`).
- `products`: Catalog across 5 therapeutic areas (`product_id`, `product_name`, `category`, `unit_cost`, `list_price`).
- `customers`: Healthcare providers (`customer_id`, `customer_name`, `customer_type`, `address`, `territory_id`).
- `orders`: Transaction ledger (`order_id`, `order_date`, `customer_id`, `rep_id`, `territory_id`, `product_id`, `quantity`, `unit_price`).

### 2. OLAP Star Schema
- **Fact Table**:
  - `olap_fact_sales`: Contains metrics (`quantity`, `unit_price`, `total_revenue`) linked to dimension keys (`date_key`, `rep_id`, `territory_id`, `product_id`, `customer_id`).
- **Dimension Tables**:
  - `olap_dim_date`: Calendar lookup with pre-calculated date attributes (`day_name`, `month_name`, `quarter`, `year`, `is_weekend`).
  - `olap_dim_rep`: Sales rep profiles denormalized with territory and region details.
  - `olap_dim_territory`: Geographic territory attributes.
  - `olap_dim_product`: Product catalog and therapeutic categories.

---

## 💡 Interview Defense & Design Decisions

### Q1: Why use a Star Schema instead of querying the 3NF tables directly?
> **Answer**: Querying 3NF tables requires joining 5 separate tables for basic sales reports. In a production database with millions of rows, multi-table joins consume heavy CPU and RAM, slowing down both analytical reporting and live application writes. The Star Schema reduces join complexity to 1-level depth (`fact_sales` $\rightarrow$ `dim_*`), enabling sub-second analytical queries.

### Q2: Why use an integer `date_key` (YYYYMMDD) instead of standard SQL `DATE`?
> **Answer**: Integer date keys (e.g., `20250115`) perform faster in table join operations than date/timestamp datatypes. Furthermore, using a dedicated date dimension allows instant filtering on attributes like quarters, day of week, or weekend indicators without executing expensive runtime date functions (like `EXTRACT(MONTH FROM date)`).

### Q3: What is the granularity of the fact table?
> **Answer**: The fact table is maintained at the **individual transaction line item granularity** (`order_id`). This preserves full drill-down capability, allowing analysts to aggregate metrics up to territory, rep, or product category level without losing item-level visibility.

### Q4: How is data quality handled during ETL?
> **Answer**: The transformation phase enforces:
> 1. Type casting for dates and numeric values.
> 2. Rounding total revenue calculations to 2 decimal places.
> 3. FK reference validation between dimensions and facts.
> 4. Structured logging printing row counts at each execution stage.

---

## 🚀 Getting Started & Execution Guide

### Prerequisites
- **Python 3.9+**
- **PostgreSQL 12+** (Running locally on port 5432)

---

### Step 1: Environment Setup

1. Clone the repository and navigate into the project directory:
   ```bash
   cd pharma_analytics
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

---

### Step 2: Configure Environment Variables

1. Copy the sample environment template to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` and set your PostgreSQL credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=pharma_analytics
   DB_USER=postgres
   DB_PASSWORD=your_actual_password
   ```

> ⚠️ **Note**: Never commit `.env` to version control. It is ignored via `.gitignore`.

---

### Step 3: Initialize Database & Run ETL Pipeline

To create the `pharma_analytics` database in PostgreSQL:
```sql
CREATE DATABASE pharma_analytics;
```

Run the pipeline end-to-end with the `--setup-db` flag to automatically apply table schemas, seed synthetic transactions, transform the dataset, and load the OLAP warehouse:

```bash
python pipeline.py --setup-db
```

#### Expected Pipeline Output:
```text
14:30:01 [INFO] Starting Pharma Sales Analytics Pipeline...
14:30:01 [INFO] Database connection test successful.
14:30:01 [INFO] INITIALIZING OLTP DATABASE & SEED DATA
14:30:01 [INFO] Applying DDL schema from 'sql/schema_oltp.sql'...
14:30:01 [INFO] OLTP schema created successfully.
14:30:01 [INFO] Seeding synthetic dataset from 'sql/seed_oltp.sql'...
14:30:02 [INFO] OLTP database seeded with realistic transactions.

14:30:02 [INFO] PHASE 1: EXTRACTING DATA FROM OLTP DATABASE
14:30:02 [INFO] [EXTRACT] Extracted   5,475 rows from OLTP table 'orders'
14:30:02 [INFO] [EXTRACT] Extracted      15 rows from OLTP table 'sales_reps'
14:30:02 [INFO] [EXTRACT] Extracted       8 rows from OLTP table 'territories'
14:30:02 [INFO] [EXTRACT] Extracted      20 rows from OLTP table 'products'
14:30:02 [INFO] [EXTRACT] Extracted     100 rows from OLTP table 'customers'

14:30:02 [INFO] PHASE 2: TRANSFORMING DATA INTO STAR SCHEMA
14:30:02 [INFO] [TRANSFORM] Created 'dim_date' with    365 records
14:30:02 [INFO] [TRANSFORM] Created 'dim_rep' with     15 records
14:30:02 [INFO] [TRANSFORM] Created 'dim_territory' with 8 records
14:30:02 [INFO] [TRANSFORM] Created 'dim_product' with 20 records
14:30:02 [INFO] [TRANSFORM] Created 'fact_sales' with 5,475 records (Total Revenue: $18,432,540.50)

14:30:02 [INFO] PHASE 3: LOADING DATA INTO OLAP WAREHOUSE & CSV
14:30:03 [INFO] [LOAD] Loaded    365 rows into PostgreSQL table 'olap_dim_date'
14:30:03 [INFO] [LOAD] Loaded     15 rows into PostgreSQL table 'olap_dim_rep'
14:30:03 [INFO] [LOAD] Loaded      8 rows into PostgreSQL table 'olap_dim_territory'
14:30:03 [INFO] [LOAD] Loaded     20 rows into PostgreSQL table 'olap_dim_product'
14:30:03 [INFO] [LOAD] Loaded  5,475 rows into PostgreSQL table 'olap_fact_sales'
14:30:03 [INFO] [EXPORT] Saved    365 rows to CSV 'output/csv/dim_date.csv'
14:30:03 [INFO] [EXPORT] Saved     15 rows to CSV 'output/csv/dim_rep.csv'
14:30:03 [INFO] [EXPORT] Saved      8 rows to CSV 'output/csv/dim_territory.csv'
14:30:03 [INFO] [EXPORT] Saved     20 rows to CSV 'output/csv/dim_product.csv'
14:30:03 [INFO] [EXPORT] Saved  5,475 rows to CSV 'output/csv/fact_sales.csv'
14:30:03 [INFO] PIPELINE COMPLETED SUCCESSFULLY IN 1.84 SECONDS
```

---

### Step 4: Connecting Power BI Desktop

1. Open **Power BI Desktop**.
2. Click **Get Data** $\rightarrow$ **Text/CSV** or **PostgreSQL Database**.
3. If using CSVs: Select all files from `output/csv/` (`fact_sales.csv`, `dim_date.csv`, `dim_rep.csv`, `dim_territory.csv`, `dim_product.csv`).
4. Establish model relationships in Power BI:
   - `fact_sales[date_key]` $\rightarrow$ `dim_date[date_key]` (1:N)
   - `fact_sales[rep_id]` $\rightarrow$ `dim_rep[rep_id]` (1:N)
   - `fact_sales[territory_id]` $\rightarrow$ `dim_territory[territory_id]` (1:N)
   - `fact_sales[product_id]` $\rightarrow$ `dim_product[product_id]` (1:N)

---

## 📁 Repository Structure

```text
pharma_analytics/
├── .env.example          # Template environment variable configuration
├── .gitignore            # Git ignore rules
├── requirements.txt      # Python dependencies
├── pipeline.py           # Main ETL pipeline orchestration entrypoint
├── README.md             # Project documentation & interview guide
├── sql/
│   ├── schema_oltp.sql   # 3NF Operational Schema DDL
│   ├── seed_oltp.sql     # Synthetic data generation script (5500+ orders)
│   └── schema_olap.sql   # Star Schema Analytical Data Warehouse DDL
├── src/
│   ├── __init__.py
│   ├── db.py             # Database engine & credential manager
│   ├── extract.py        # OLTP extraction module
│   ├── transform.py      # Star schema transformation engine
│   └── load.py           # OLAP warehouse loader & CSV exporter
└── output/
    └── csv/              # Exported star schema CSV files for BI
```
