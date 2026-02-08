import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_URL = "http://books.toscrape.com/"

def scrape_books(max_pages=1):
    all_books = []
    
    for page in range(1, max_pages + 1):
        url = f"{BASE_URL}catalogue/page-{page}.html"
        if page == 1:
            url = f"{BASE_URL}index.html" # First page URL is different or redirected
            
        logger.info(f"Scraping current page: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            break
            
        soup = BeautifulSoup(response.text, 'html.parser')
        books = soup.find_all('article', class_='product_pod')
        
        for book in books:
            title = book.h3.a['title']
            price = book.find('p', class_='price_color').text
            availability = book.find('p', class_='instock availability').text.strip()
            
            # Get product detail link
            rel_link = book.h3.a['href']
            if 'catalogue/' not in rel_link:
                product_url = BASE_URL + "catalogue/" + rel_link
            else:
                product_url = BASE_URL + rel_link
                
            try:
                prod_resp = requests.get(product_url)
                prod_soup = BeautifulSoup(prod_resp.text, 'html.parser')
                # Category is usually in breadcrumbs: Home > Books > [Category] > [Title]
                breadcrumb = prod_soup.find('ul', class_='breadcrumb')
                category = breadcrumb.find_all('li')[2].text.strip() if breadcrumb else "Unknown"
            except Exception as e:
                logger.warning(f"Could not fetch category for {title}: {e}")
                category = "Unknown"
            
            all_books.append({
                'title': title,
                'price_gbp': price,
                'category': category,
                'availability': availability
            })
            
    return pd.DataFrame(all_books)

if __name__ == "__main__":
    df = scrape_books(max_pages=1)
    # Ensure raw directory exists
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/products_raw.csv', index=False)
    logger.info(f"Scraped {len(df)} books and saved to data/raw/products_raw.csv")
