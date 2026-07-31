"""
Transform Module for Pharma Sales ETL Pipeline.
Transforms raw normalized OLTP DataFrames into an OLAP Star Schema model:
  - Dimensions: dim_date, dim_rep, dim_territory, dim_product
  - Fact: fact_sales
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)


def build_dim_date(orders_df: pd.DataFrame) -> pd.DataFrame:
    """Generates dim_date table covering all unique dates present in orders."""
    dates = pd.to_datetime(orders_df['order_date']).unique()
    date_range = pd.date_range(start=dates.min(), end=dates.max())

    dim_date = pd.DataFrame({'full_date': date_range})
    dim_date['date_key'] = dim_date['full_date'].dt.strftime('%Y%m%d').astype(int)
    dim_date['full_date'] = dim_date['full_date'].dt.date
    
    dim_date_dt = pd.to_datetime(dim_date['full_date'])
    dim_date['day_of_week'] = dim_date_dt.dt.dayofweek + 1
    dim_date['day_name'] = dim_date_dt.dt.day_name()
    dim_date['month'] = dim_date_dt.dt.month
    dim_date['month_name'] = dim_date_dt.dt.month_name()
    dim_date['quarter'] = dim_date_dt.dt.quarter
    dim_date['quarter_name'] = 'Q' + dim_date['quarter'].astype(str)
    dim_date['year'] = dim_date_dt.dt.year
    dim_date['is_weekend'] = dim_date['day_of_week'].isin([6, 7])

    # Reorder columns
    cols = [
        'date_key', 'full_date', 'day_of_week', 'day_name', 
        'month', 'month_name', 'quarter', 'quarter_name', 'year', 'is_weekend'
    ]
    return dim_date[cols]


def build_dim_rep(sales_reps_df: pd.DataFrame, territories_df: pd.DataFrame) -> pd.DataFrame:
    """Transforms sales reps and denormalizes territory details into dim_rep."""
    dim_rep = sales_reps_df.merge(
        territories_df[['territory_id', 'territory_name', 'region']], 
        on='territory_id', 
        how='left'
    )
    dim_rep['rep_name'] = dim_rep['first_name'] + ' ' + dim_rep['last_name']
    
    cols = ['rep_id', 'rep_name', 'email', 'hire_date', 'territory_name', 'region']
    return dim_rep[cols]


def build_dim_territory(territories_df: pd.DataFrame) -> pd.DataFrame:
    """Transforms territories into dim_territory."""
    cols = ['territory_id', 'territory_name', 'region']
    return territories_df[cols].copy()


def build_dim_product(products_df: pd.DataFrame) -> pd.DataFrame:
    """Transforms products into dim_product."""
    cols = ['product_id', 'product_name', 'category', 'unit_cost', 'list_price']
    return products_df[cols].copy()


def build_fact_sales(orders_df: pd.DataFrame) -> pd.DataFrame:
    """Transforms orders into fact_sales table with date_key surrogate key and total_revenue calculation."""
    fact = orders_df.copy()
    
    # Calculate date_key surrogate key (YYYYMMDD)
    order_dates = pd.to_datetime(fact['order_date'])
    fact['date_key'] = order_dates.dt.strftime('%Y%m%d').astype(int)
    
    # Calculate total revenue
    fact['total_revenue'] = (fact['quantity'] * fact['unit_price']).round(2)
    
    cols = [
        'order_id', 'date_key', 'rep_id', 'territory_id', 
        'product_id', 'customer_id', 'quantity', 'unit_price', 'total_revenue'
    ]
    return fact[cols]


def transform_oltp_to_olap(oltp_data: dict) -> dict:
    """
    Transforms dictionary of raw OLTP DataFrames into an OLAP Star Schema dictionary.
    Returns:
        dict containing 'dim_date', 'dim_rep', 'dim_territory', 'dim_product', 'fact_sales' DataFrames.
    """
    logger.info("==========================================")
    logger.info("PHASE 2: TRANSFORMING DATA INTO STAR SCHEMA")
    logger.info("==========================================")

    orders_df = oltp_data['orders']
    sales_reps_df = oltp_data['sales_reps']
    territories_df = oltp_data['territories']
    products_df = oltp_data['products']

    # 1. Transform Dimensions
    dim_date = build_dim_date(orders_df)
    logger.info(f"[TRANSFORM] Created 'dim_date' with {len(dim_date):>6,} records")

    dim_rep = build_dim_rep(sales_reps_df, territories_df)
    logger.info(f"[TRANSFORM] Created 'dim_rep' with {len(dim_rep):>6,} records")

    dim_territory = build_dim_territory(territories_df)
    logger.info(f"[TRANSFORM] Created 'dim_territory' with {len(dim_territory):>6,} records")

    dim_product = build_dim_product(products_df)
    logger.info(f"[TRANSFORM] Created 'dim_product' with {len(dim_product):>6,} records")

    # 2. Transform Fact Table
    fact_sales = build_fact_sales(orders_df)
    total_rev = fact_sales['total_revenue'].sum()
    logger.info(f"[TRANSFORM] Created 'fact_sales' with {len(fact_sales):>6,} records (Total Revenue: ${total_rev:,.2f})")

    logger.info(f"Successfully transformed data into 4 dimensions and 1 fact table.\n")

    return {
        'dim_date': dim_date,
        'dim_rep': dim_rep,
        'dim_territory': dim_territory,
        'dim_product': dim_product,
        'fact_sales': fact_sales
    }
