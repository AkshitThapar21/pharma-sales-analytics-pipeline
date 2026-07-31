"""
Load Module for Pharma Sales ETL Pipeline.
Loads transformed Star Schema DataFrames into:
  1. PostgreSQL OLAP database tables (olap_dim_date, olap_dim_rep, olap_dim_territory, olap_dim_product, olap_fact_sales)
  2. CSV files exported to output/csv/ directory for direct BI integration (Power BI / Tableau).
"""

import os
import logging
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)

# Map transformed dataframe names to database table names
TABLE_NAME_MAP = {
    'dim_date': 'olap_dim_date',
    'dim_rep': 'olap_dim_rep',
    'dim_territory': 'olap_dim_territory',
    'dim_product': 'olap_dim_product',
    'fact_sales': 'olap_fact_sales'
}


def ensure_olap_tables_exist(engine: Engine):
    """Executes schema_olap.sql script to ensure destination OLAP tables exist."""
    sql_file_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'schema_olap.sql')
    if os.path.exists(sql_file_path):
        with open(sql_file_path, 'r') as f:
            sql_script = f.read()
        with engine.begin() as conn:
            conn.execute(text(sql_script))
        logger.info("[LOAD] Initialized OLAP Star Schema tables in PostgreSQL.")
    else:
        logger.warning(f"[LOAD] schema_olap.sql not found at {sql_file_path}. Skipping schema creation.")


def load_to_postgres(star_schema: dict, engine: Engine):
    """Loads transformed DataFrames into PostgreSQL OLAP tables using pandas to_sql."""
    # Ensure tables exist
    ensure_olap_tables_exist(engine)

    # Order of loading (Dimensions first, Fact table last to maintain FK constraints)
    load_order = ['dim_date', 'dim_rep', 'dim_territory', 'dim_product', 'fact_sales']

    with engine.begin() as conn:
        for df_name in load_order:
            db_table = TABLE_NAME_MAP[df_name]
            df = star_schema[df_name]
            
            # Clear existing data in destination table before loading
            conn.execute(text(f"TRUNCATE TABLE {db_table} CASCADE;"))
            
            # Append rows to destination table
            df.to_sql(
                name=db_table,
                con=conn,
                if_exists='append',
                index=False,
                method='multi',
                chunksize=1000
            )
            logger.info(f"[LOAD] Loaded {len(df):>6,} rows into PostgreSQL table '{db_table}'")


def export_to_csv(star_schema: dict, output_dir: str = 'output/csv'):
    """Exports Star Schema DataFrames to CSV files for Power BI / Tableau Desktop."""
    os.makedirs(output_dir, exist_ok=True)
    
    for df_name, df in star_schema.items():
        csv_filename = f"{df_name}.csv"
        csv_path = os.path.join(output_dir, csv_filename)
        df.to_csv(csv_path, index=False)
        logger.info(f"[EXPORT] Saved {len(df):>6,} rows to CSV '{csv_path}'")


def load_olap_data(star_schema: dict, engine: Engine, output_dir: str = 'output/csv'):
    """
    Main load entrypoint. Executes database load and CSV export.
    """
    logger.info("==========================================")
    logger.info("PHASE 3: LOADING DATA INTO OLAP WAREHOUSE & CSV")
    logger.info("==========================================")

    # 1. Load to PostgreSQL
    load_to_postgres(star_schema, engine)

    # 2. Export CSV files
    logger.info("------------------------------------------")
    export_to_csv(star_schema, output_dir)

    logger.info("Successfully completed Load phase.\n")
