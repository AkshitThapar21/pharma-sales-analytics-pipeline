"""
==============================================================================
PHARMA SALES ANALYTICS ETL PIPELINE
==============================================================================
Orchestration Script for Pharma Sales Data Pipeline.
Flow:
  1. Extract: Pull raw relational data from OLTP PostgreSQL tables.
  2. Transform: Clean and build Star Schema dimensions (dim_date, dim_rep, 
     dim_territory, dim_product) and fact table (fact_sales).
  3. Load: Write Star Schema into OLAP database tables and export CSV files.
==============================================================================
"""

import sys
import time
import argparse
import logging
from pathlib import Path
from sqlalchemy import text

# Import pipeline components
from src.db import get_engine, test_connection
from src.extract import extract_oltp_data
from src.transform import transform_oltp_to_olap
from src.load import load_olap_data


def setup_logging():
    """Configures structured console logging for pipeline execution."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%H:%M:%S',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


def initialize_oltp_database(engine):
    """Initializes and seeds the OLTP PostgreSQL database if requested."""
    logging.info("==========================================")
    logging.info("INITIALIZING OLTP DATABASE & SEED DATA")
    logging.info("==========================================")
    
    base_dir = Path(__file__).parent
    schema_path = base_dir / 'sql' / 'schema_oltp.sql'
    seed_path = base_dir / 'sql' / 'seed_oltp.sql'

    if not schema_path.exists() or not seed_path.exists():
        logging.error("SQL schema or seed files missing in sql/ directory.")
        sys.exit(1)

    with engine.begin() as conn:
        logging.info(f"Applying DDL schema from '{schema_path}'...")
        conn.execute(text(schema_path.read_text()))
        logging.info("OLTP schema created successfully.")

        logging.info(f"Seeding synthetic dataset from '{seed_path}'...")
        conn.execute(text(seed_path.read_text()))
        logging.info("OLTP database seeded with realistic transactions.\n")


def run_pipeline(setup_db: bool = False, output_csv_dir: str = 'output/csv'):
    """Executes the full end-to-end ETL pipeline."""
    start_time = time.time()
    
    logging.info("Starting Pharma Sales Analytics Pipeline...")
    logging.info("------------------------------------------")

    # 0. Test Database Connection
    if not test_connection():
        logging.error("Could not connect to PostgreSQL database. Check your .env file credentials.")
        sys.exit(1)

    engine = get_engine()

    # Optional: Setup and Seed OLTP Database
    if setup_db:
        initialize_oltp_database(engine)

    # 1. Extract
    oltp_data = extract_oltp_data(engine)

    # 2. Transform
    star_schema = transform_oltp_to_olap(oltp_data)

    # 3. Load & Export CSV
    load_olap_data(star_schema, engine, output_dir=output_csv_dir)

    elapsed_time = time.time() - start_time
    logging.info("==========================================")
    logging.info(f"PIPELINE COMPLETED SUCCESSFULLY IN {elapsed_time:.2f} SECONDS")
    logging.info("==========================================")


def main():
    setup_logging()
    parser = argparse.ArgumentParser(
        description="Pharma Sales Analytics Pipeline - OLTP to OLAP ETL Process"
    )
    parser.add_argument(
        '--setup-db', 
        action='store_true', 
        help="Run DDL and seed scripts to populate initial OLTP data before running ETL"
    )
    parser.add_argument(
        '--csv-dir', 
        default='output/csv', 
        help="Directory to save exported CSV files for BI tools (default: output/csv)"
    )

    args = parser.parse_args()
    run_pipeline(setup_db=args.setup_db, output_csv_dir=args.csv_dir)


if __name__ == '__main__':
    main()
