-- Create database
CREATE DATABASE IF NOT EXISTS sales;

-- Create customers table
CREATE EXTERNAL TABLE sales.customers (
    customer_id BIGINT,
    name STRING,
    email STRING,
    region STRING,
    country STRING,
    created_at TIMESTAMP,
    status STRING
)
STORED AS PARQUET
LOCATION 's3://bucket/sales/customers/';

-- Create orders table
CREATE EXTERNAL TABLE sales.orders (
    order_id BIGINT,
    customer_id BIGINT,
    product_id BIGINT,
    quantity INT,
    total DOUBLE,
    order_date DATE,
    status STRING,
    shipping_address STRING
)
STORED AS PARQUET
LOCATION 's3://bucket/sales/orders/';

-- Create products table
CREATE EXTERNAL TABLE sales.products (
    product_id BIGINT,
    name STRING,
    category STRING,
    price DOUBLE,
    description STRING,
    in_stock BOOLEAN,
    created_at TIMESTAMP
)
STORED AS PARQUET
LOCATION 's3://bucket/sales/products/';

-- Create analytics database
CREATE DATABASE IF NOT EXISTS analytics;

-- Create user_behavior table
CREATE EXTERNAL TABLE analytics.user_behavior (
    user_id BIGINT,
    session_id STRING,
    page_url STRING,
    time_spent INT,
    event_type STRING,
    timestamp TIMESTAMP,
    device_type STRING
)
STORED AS PARQUET
LOCATION 's3://bucket/analytics/user_behavior/';

-- Create metrics table
CREATE EXTERNAL TABLE analytics.metrics (
    metric_id BIGINT,
    metric_name STRING,
    value DOUBLE,
    date DATE,
    dimension STRING,
    category STRING
)
STORED AS PARQUET
LOCATION 's3://bucket/analytics/metrics/';
