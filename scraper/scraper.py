import requests
from bs4 import BeautifulSoup
import time
import random
from utils.headers import get_headers

HEADERS = {
    "user-Agent": "Mozilla/5.0"
}

# =========================
# Site 1: Amazon Scraper
# =========================

def scrape_amazon(query="books"):
    url = f"https://www.amazon.in/s?k={query}"

    session = requests.Session()
    response = session.get(url, headers=get_headers())

    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    items = soup.select("div.s-result-item")

    for item in items:
        try:
            name = item.select_one("h2 span").text
            price = item.select_one(".a-price-whole").text.replace(",", "")

            products.append({
                "name": name,
                "price": price,
                "rating": "Four",
                "source": "Amazon"
            })

        except:
            continue

        time.sleep(random.uniform(2, 4))  # Amazon needs slower

    return products

# =========================
# Site 2: BooksToScrape
# =========================
def scrape_books():
    url = "https://books.toscrape.com/catalogue/category/books_1/index.html"
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    items = soup.select(".product_pod")

    for item in items:
        name = item.h3.a["title"]
        price = item.select_one(".price_color").text.replace("£", "")
        rating = item.p["class"][1]

        products.append({
            "name": name,
            "price": price,
            "rating": rating,
            "source": "BooksToScrape"
        })

        time.sleep(random.uniform(0.5, 1.5))

    return products

# =========================
# Combined Scraper
# =========================
def scrape_products():
    all_products = []

    from scraper.scraper import scrape_books
    all_products.extend(scrape_books())

    try:
        all_products.extend(scrape_amazon("books"))
    except Exception as e:
        print("Amazon failed:", e)

    return all_products

