from airflow.decorators import dag, task
from datetime import datetime, timedelta
import sys
import os

# Add scripts directory to path to allow importing our modular scripts
sys.path.append('/opt/airflow')

from scripts.scrape import scrape_books
from scripts.fetch_exchange_rate import fetch_and_store_exchange_rate
from scripts.transform import transform_data
from scripts.load import load_data

# Default Arguments
default_args = {
    'owner': 'dinesh',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

@dag(
    dag_id="product_intelligence_pipeline",
    description="Daily pipeline for scraping and processing product data using TaskFlow API",
    default_args=default_args,
    start_date=datetime(2024, 1, 1), # Using 2024 to ensure it can run
    schedule="@daily",
    catchup=False,
    tags=['scraping', 'etl']
)
def product_intelligence_pipeline():

    @task()
    def scrape_products_task():
        """Scrapes books and saves raw data to CSV"""
        df = scrape_books(max_pages=1)
        os.makedirs('/opt/airflow/data/raw', exist_ok=True)
        path = '/opt/airflow/data/raw/products_raw.csv'
        df.to_csv(path, index=False)
        return path

    @task()
    def fetch_exchange_rate_task():
        """Fetches GBP to INR rate and stores in DB"""
        fetch_and_store_exchange_rate()
        return "rate_updated"

    @task()
    def transform_products_task(raw_path: str, rate_status: str):
        """Transforms raw data using the latest exchange rate from DB"""
        # Note: raw_path and rate_status are passed to ensure task dependency
        transform_data()
        return "transformed_successfully"

    @task()
    def load_products_task(transform_status: str):
        """Loads cleaned data into final products table"""
        load_data()
        return "loaded_to_postgres"

    # Define Pipeline Flow using TaskFlow dependencies
    # 1. Start Scrape and Fetch Exchange Rate in parallel
    raw_file_location = scrape_products_task()
    exchange_status = fetch_exchange_rate_task()

    # 2. Transform only after BOTH scrape and exchange rate are done
    # We pass 'exchange_status' as an argument to force the dependency
    transformed_status = transform_products_task(raw_file_location, exchange_status)

    # 3. Load only after transformation is finished
    load_products_task(transformed_status)

# Instantiate the DAG
dag = product_intelligence_pipeline()
