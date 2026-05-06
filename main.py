from scraper.scraper import scrape_products
from processing.cleaner import clean_data
from database.db import store_data
from processing.alerts import check_price_drop
from processing.comparator import compare_prices

def run_pipeline():
    print("Starting scraping...")

    raw_data = scrape_products()
    print(f"Scraped {len(raw_data)} products")

    clean_df = clean_data(raw_data)
    print("Data cleaned")

    # NEW: Comparison
    comparison_df = compare_prices(clean_df)
    print("Price comparison done")

    print(comparison_df.head())

    check_price_drop(clean_df)

    store_data(clean_df)
    print("Data stored in database")

if __name__ == "__main__":
    run_pipeline()