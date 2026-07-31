"""
Extract Module for Pharma Sales ETL Pipeline.
Extracts raw data from OLTP database tables into pandas DataFrames.
"""

import logging
import pandas as pd
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def extract_oltp_data(engine: Engine) -> dict:
    """
    Extracts data from OLTP schema tables: orders, sales_reps, territories, products, customers.
    Returns a dictionary containing pandas DataFrames for each table.
    """
    logger.info("==========================================")
    logger.info("PHASE 1: EXTRACTING DATA FROM OLTP DATABASE")
    logger.info("==========================================")

    extracted_tables = {}

    queries = {
        "orders": "SELECT order_id, order_date, customer_id, rep_id, territory_id, product_id, quantity, unit_price FROM orders ORDER BY order_id;",
        "sales_reps": "SELECT rep_id, first_name, last_name, email, hire_date, territory_id FROM sales_reps ORDER BY rep_id;",
        "territories": "SELECT territory_id, territory_name, region FROM territories ORDER BY territory_id;",
        "products": "SELECT product_id, product_name, category, unit_cost, list_price FROM products ORDER BY product_id;",
        "customers": "SELECT customer_id, customer_name, customer_type, address, territory_id FROM customers ORDER BY customer_id;"
    }

    try:
        with engine.connect() as conn:
            for table_name, query in queries.items():
                df = pd.read_sql(query, conn)
                extracted_tables[table_name] = df
                logger.info(f"[EXTRACT] Extracted {len(df):>6,} rows from OLTP table '{table_name}'")

        logger.info(f"Successfully extracted {len(extracted_tables)} OLTP datasets.\n")
        return extracted_tables

    except Exception as e:
        logger.error(f"Error during data extraction: {e}")
        raise
