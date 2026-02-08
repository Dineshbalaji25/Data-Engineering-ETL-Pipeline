-- Create staging table for exchange rates
CREATE TABLE IF NOT EXISTS staging_exchange_rates (
    id SERIAL PRIMARY KEY,
    currency_from VARCHAR(3) NOT NULL,
    currency_to VARCHAR(3) NOT NULL,
    rate DECIMAL(18, 6) NOT NULL,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    exchange_date DATE NOT NULL
);

-- Create optional raw products table
CREATE TABLE IF NOT EXISTS raw_products (
    id SERIAL PRIMARY KEY,
    title TEXT,
    price_gbp TEXT,
    category TEXT,
    availability TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create final products table
CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(64) PRIMARY KEY,
    title TEXT NOT NULL,
    category VARCHAR(255),
    price_gbp DECIMAL(10, 2),
    price_inr DECIMAL(10, 2),
    availability VARCHAR(100),
    price_tier VARCHAR(20),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
