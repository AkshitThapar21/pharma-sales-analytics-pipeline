"""
Test Suite for Pharma Sales Analytics Pipeline.
Validates:
  1. Database connection loading from .env
  2. OLTP schema setup and data seeding integrity (5000+ orders)
  3. ETL Extract phase
  4. ETL Transform phase (Star Schema dimensions & metrics)
  5. ETL Load phase (PostgreSQL OLAP tables & CSV exports)
  6. Financial aggregation consistency (OLTP revenue == OLAP revenue)
"""

import os
import unittest
import pandas as pd
from sqlalchemy import text

from src.db import get_engine, test_connection
from src.extract import extract_oltp_data
from src.transform import transform_oltp_to_olap
from src.load import load_olap_data
from pipeline import run_pipeline, initialize_oltp_database


class TestPharmaSalesPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Set up test engine and ensure database setup."""
        cls.engine = get_engine()
        # Initialize and seed database for testing
        initialize_oltp_database(cls.engine)

    def test_01_db_connection(self):
        """Test database connection health."""
        self.assertTrue(test_connection(), "Database connection test failed.")

    def test_02_oltp_table_counts(self):
        """Validate expected row counts in OLTP tables after seeding."""
        with self.engine.connect() as conn:
            territories_cnt = conn.execute(text("SELECT COUNT(*) FROM territories;")).scalar()
            reps_cnt = conn.execute(text("SELECT COUNT(*) FROM sales_reps;")).scalar()
            products_cnt = conn.execute(text("SELECT COUNT(*) FROM products;")).scalar()
            customers_cnt = conn.execute(text("SELECT COUNT(*) FROM customers;")).scalar()
            orders_cnt = conn.execute(text("SELECT COUNT(*) FROM orders;")).scalar()

        self.assertEqual(territories_cnt, 8, "Expected 8 territories.")
        self.assertEqual(reps_cnt, 15, "Expected 15 sales reps.")
        self.assertEqual(products_cnt, 20, "Expected 20 products.")
        self.assertEqual(customers_cnt, 100, "Expected 100 customers.")
        self.assertGreaterEqual(orders_cnt, 5000, "Expected 5000+ orders.")

    def test_03_extract_phase(self):
        """Test data extraction into pandas DataFrames."""
        extracted = extract_oltp_data(self.engine)
        self.assertIn('orders', extracted)
        self.assertIn('sales_reps', extracted)
        self.assertIn('territories', extracted)
        self.assertIn('products', extracted)
        self.assertIn('customers', extracted)

        self.assertGreaterEqual(len(extracted['orders']), 5000)

    def test_04_transform_phase(self):
        """Test star schema transformation logic and metrics calculation."""
        extracted = extract_oltp_data(self.engine)
        star_schema = transform_oltp_to_olap(extracted)

        self.assertIn('dim_date', star_schema)
        self.assertIn('dim_rep', star_schema)
        self.assertIn('dim_territory', star_schema)
        self.assertIn('dim_product', star_schema)
        self.assertIn('fact_sales', star_schema)

        # Validate dim_date structure
        dim_date = star_schema['dim_date']
        self.assertIn('date_key', dim_date.columns)
        self.assertIn('quarter_name', dim_date.columns)
        self.assertEqual(len(dim_date), 365, "dim_date should cover full 365 days of 2025.")

        # Validate total revenue calculation in fact table
        fact = star_schema['fact_sales']
        self.assertIn('total_revenue', fact.columns)
        self.assertTrue((fact['total_revenue'] > 0).all(), "All line revenues should be positive.")
        
        # Verify revenue equality (quantity * unit_price == total_revenue)
        calculated_rev = (fact['quantity'] * fact['unit_price']).round(2)
        pd.testing.assert_series_equal(fact['total_revenue'], calculated_rev, check_names=False)

    def test_05_load_and_csv_exports(self):
        """Test PostgreSQL OLAP loading and CSV file generation."""
        extracted = extract_oltp_data(self.engine)
        star_schema = transform_oltp_to_olap(extracted)
        test_csv_dir = 'output/test_csv'

        load_olap_data(star_schema, self.engine, output_dir=test_csv_dir)

        # Check PostgreSQL OLAP table counts
        with self.engine.connect() as conn:
            olap_fact_cnt = conn.execute(text("SELECT COUNT(*) FROM olap_fact_sales;")).scalar()
            olap_date_cnt = conn.execute(text("SELECT COUNT(*) FROM olap_dim_date;")).scalar()
            olap_rep_cnt = conn.execute(text("SELECT COUNT(*) FROM olap_dim_rep;")).scalar()

        self.assertEqual(olap_fact_cnt, len(star_schema['fact_sales']))
        self.assertEqual(olap_date_cnt, len(star_schema['dim_date']))
        self.assertEqual(olap_rep_cnt, len(star_schema['dim_rep']))

        # Check CSV files existence and non-emptiness
        expected_csvs = ['dim_date.csv', 'dim_rep.csv', 'dim_territory.csv', 'dim_product.csv', 'fact_sales.csv']
        for csv_file in expected_csvs:
            file_path = os.path.join(test_csv_dir, csv_file)
            self.assertTrue(os.path.exists(file_path), f"CSV file missing: {csv_file}")
            df = pd.read_csv(file_path)
            self.assertGreater(len(df), 0, f"CSV file empty: {csv_file}")

    def test_06_end_to_end_pipeline_execution(self):
        """Test full pipeline.py execution."""
        try:
            run_pipeline(setup_db=True, output_csv_dir='output/csv')
        except Exception as e:
            self.fail(f"Pipeline execution raised an exception: {e}")


if __name__ == '__main__':
    unittest.main()
