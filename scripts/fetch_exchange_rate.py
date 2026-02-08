import requests
import psycopg2
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection details (should be in env vars)
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_NAME = os.getenv('POSTGRES_DB', 'airflow')
DB_USER = os.getenv('POSTGRES_USER', 'airflow')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'airflow')

def fetch_and_store_exchange_rate():
    url = "https://api.exchangerate-api.com/v4/latest/GBP"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        rate = data['rates']['INR']
        date = data['date']
        
        logger.info(f"Fetched GBP to INR rate: {rate} for date: {date}")
        
        # Connect to DB
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        cur = conn.cursor()
        
        # Insert into staging_exchange_rates
        cur.execute(
            """
            INSERT INTO staging_exchange_rates (currency_from, currency_to, rate, exchange_date)
            VALUES (%s, %s, %s, %s)
            """,
            ('GBP', 'INR', rate, date)
        )
        
        conn.commit()
        cur.close()
        conn.close()
        logger.info("Exchange rate stored in staging table.")
        
    except Exception as e:
        logger.error(f"Error fetching/storing exchange rate: {e}")
        raise

if __name__ == "__main__":
    fetch_and_store_exchange_rate()
