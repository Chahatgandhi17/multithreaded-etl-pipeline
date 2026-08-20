"""
scraper.py
----------
Extraction layer: fetches HTML pages and parses out product data
(name, price, availability, rating) using BeautifulSoup.

Target site: http://books.toscrape.com
This is a public sandbox site built specifically for scraping practice,
structured like a typical e-commerce catalogue (product name, price,
stock status) -- so the logic here transfers directly to real e-commerce
sites if you swap the URL + CSS selectors.
"""

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {"User-Agent": "Mozilla/5.0 (ETL-Learning-Project)"}

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def fetch_page(page_num: int, timeout: int = 10) -> str | None:
    """Fetch raw HTML for a given catalogue page number. Returns None on failure."""
    url = BASE_URL.format(page_num)
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        print(f"[WARN] Failed to fetch page {page_num}: {e}")
        return None


def parse_products(html: str) -> list[dict]:
    """Parse a catalogue page's HTML and extract product records."""
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    products = []

    for article in soup.select("article.product_pod"):
        name_tag = article.select_one("h3 a")
        price_tag = article.select_one("p.price_color")
        stock_tag = article.select_one("p.instock.availability")
        rating_tag = article.select_one("p.star-rating")

        products.append({
            "name": name_tag["title"].strip() if name_tag else None,
            "price_raw": price_tag.text.strip() if price_tag else None,
            "availability_raw": stock_tag.text.strip() if stock_tag else None,
            "rating_word": rating_tag["class"][1] if rating_tag and len(rating_tag["class"]) > 1 else None,
        })

    return products


def scrape_page(page_num: int) -> list[dict]:
    """Combined fetch + parse for a single page. Used by both sequential and threaded runs."""
    html = fetch_page(page_num)
    return parse_products(html)
