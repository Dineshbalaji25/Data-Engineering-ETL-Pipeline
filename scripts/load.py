import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_NAME = os.getenv('POSTGRES_DB', 'airflow')
DB_USER = os.getenv('POSTGRES_USER', 'airflow')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'airflow')
DATA_ROOT = os.getenv('DATA_ROOT', '/opt/airflow/data')

def load_data():
    clean_file = os.path.join(DATA_ROOT, 'processed/products_clean.csv')
    if not os.path.exists(clean_file):
        logger.error(f"Clean data file not found at {clean_file}")
        return
    
    df = pd.read_csv(clean_file)
    
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    cur = conn.cursor()
    
    query = """
    INSERT INTO products (product_id, title, category, price_gbp, price_inr, availability, price_tier)
    VALUES %s
    ON CONFLICT (product_id) DO UPDATE SET
        title = EXCLUDED.title,
        category = EXCLUDED.category,
        price_gbp = EXCLUDED.price_gbp,
        price_inr = EXCLUDED.price_inr,
        availability = EXCLUDED.availability,
        price_tier = EXCLUDED.price_tier,
        last_updated = CURRENT_TIMESTAMP
    """
    
    values = [tuple(x) for x in df.to_numpy()]
    execute_values(cur, query, values)
    
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Loaded {len(df)} records into products table.")

if __name__ == "__main__":
    load_data()
