# Product Pricing Intelligence Pipeline

This project implements a daily data pipeline orchestrated by Apache Airflow. It scrapes product data from `books.toscrape.com`, enriches it with GBP-to-INR exchange rates, transforms it, and loads it into a PostgreSQL database.

## Architecture

1.  **Scraper**: Extracts title, price, category, and availability from `books.toscrape.com`.
2.  **Exchange Rate Fetcher**: Retrieves daily GBP-to-INR rate from a public API and stores it in a staging table.
3.  **Transformer**: 
    - Cleans and structures raw data.
    - Normalizes categories.
    - Converts prices to INR using the latest exchange rate.
    - Generates a stable product ID using Hash (Title + Category + Price).
    - Derives price tiers (Cheap, Moderate, Expensive).
4.  **Loader**: Performs an UPSERT operation into the final `products` table.

## Project Structure

- `dags/`: Airflow DAG definitions.
- `scripts/`: Modular Python scripts for each pipeline stage.
- `sql/`: SQL scripts for database schema initialization.
- `data/`: Local storage for raw and processed CSV files (shared volume in Docker).
- `Dockerfile` & `docker-compose.yml`: Containerization setup.

## Database Schema

### `staging_exchange_rates`
- `id`: Serial Primary Key.
- `currency_from`, `currency_to`: ISO currency codes.
- `rate`: Exchange rate (Decimal).
- `exchange_date`: Date of the rate.

### `products` (Final Table)
- `product_id`: SHA-256 Hash (Primary Key).
- `title`: Product title.
- `category`: Product category.
- `price_gbp`: Original price in GBP.
- `price_inr`: Converted price in INR.
- `availability`: "In Stock" or "Out of Stock".
- `price_tier`: "Cheap", "Moderate", or "Expensive".
- `last_updated`: Timestamp of the last update.

## Getting Started

### Prerequisites
- Docker and Docker Compose installed.

### Running the Pipeline
1.  Clone the repository and navigate to the project root.
2.  Start the services:
    ```bash
    docker-compose up -d --build
    ```
3.  Access the Airflow UI at `http://localhost:8080` (Username: `admin`, Password: `admin`).
4.  Unpause the `product_intelligence_pipeline` DAG to start the daily run.

### Testing Individual Stages
You can test scripts manually by exec-ing into the scheduler container:
```bash
docker exec -it <scheduler_container_id> bash
python scripts/scrape.py
python scripts/fetch_exchange_rate.py
# etc.
```

## Configuration
Database connection details and data paths are managed via environment variables in `docker-compose.yml`.
- `POSTGRES_HOST`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `DATA_ROOT`
