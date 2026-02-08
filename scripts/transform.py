import pandas as pd
import psycopg2
import hashlib
import os
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_NAME = os.getenv('POSTGRES_DB', 'airflow')
DB_USER = os.getenv('POSTGRES_USER', 'airflow')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'airflow')
DATA_ROOT = os.getenv('DATA_ROOT', '/opt/airflow/data')

def get_latest_exchange_rate():
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    cur = conn.cursor()
    cur.execute("SELECT rate FROM staging_exchange_rates ORDER BY exchange_date DESC, fetched_at DESC LIMIT 1")
    rate = cur.fetchone()[0]
    cur.close()
    conn.close()
    return float(rate)

def generate_product_id(row):
    input_str = f"{row['title']}_{row['category']}_{row['price_gbp']}"
    return hashlib.sha256(input_str.encode()).hexdigest()

def clean_price(price_str):
    if not isinstance(price_str, str): return 0.0
    return float(re.sub(r'[^\d.]', '', price_str))

def parse_availability(avail_str):
    if 'In stock' in str(avail_str):
        return 'In Stock'
    return 'Out of Stock'

def get_price_tier(price_inr):
    if price_inr < 1000:
        return 'Cheap'
    elif price_inr < 3000:
        return 'Moderate'
    else:
        return 'Expensive'

def transform_data():
    raw_file = os.path.join(DATA_ROOT, 'raw/products_raw.csv')
    if not os.path.exists(raw_file):
        logger.error(f"Raw data file not found at {raw_file}")
        return
    
    df = pd.read_csv(raw_file)
    rate = get_latest_exchange_rate()
    
    df['price_gbp_val'] = df['price_gbp'].apply(clean_price)
    df['price_inr'] = df['price_gbp_val'] * rate
    df['title'] = df['title'].str.strip()
    df['category'] = df['category'].str.strip().str.title()
    df['availability_clean'] = df['availability'].apply(parse_availability)
    df['product_id'] = df.apply(generate_product_id, axis=1)
    df['price_tier'] = df['price_inr'].apply(get_price_tier)
    
    final_df = df[[
        'product_id', 'title', 'category', 'price_gbp_val', 
        'price_inr', 'availability_clean', 'price_tier'
    ]].rename(columns={'price_gbp_val': 'price_gbp', 'availability_clean': 'availability'})
    
    processed_dir = os.path.join(DATA_ROOT, 'processed')
    os.makedirs(processed_dir, exist_ok=True)
    final_df.to_csv(os.path.join(processed_dir, 'products_clean.csv'), index=False)
    logger.info("Data transformation complete.")

if __name__ == "__main__":
    transform_data()
