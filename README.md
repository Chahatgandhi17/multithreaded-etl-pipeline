# Multithreaded ETL Pipeline (E-Commerce Product Data)

A multithreaded ETL (Extract, Transform, Load) pipeline that scrapes product
data (name, price, stock, rating) from an e-commerce catalogue, cleans it
with Pandas, and loads it into CSV and SQLite.

Target site: [books.toscrape.com](http://books.toscrape.com) — a public
sandbox site built specifically for scraping practice, with the same
catalogue/product-page structure as a real e-commerce store.

## Why multithreading?

Scraping is **I/O-bound** — most of the time is spent waiting on network
responses, not doing CPU work. Threads can overlap those waits, so instead
of waiting for page 1 to fully download before requesting page 2, we fire
off many requests concurrently. This is done with Python's
`concurrent.futures.ThreadPoolExecutor`.

## Project structure

```
ecommerce_etl/
├── scraper.py     # Extract: HTTP requests + BeautifulSoup parsing
├── transform.py   # Transform: Pandas cleaning (prices, stock, ratings, dedup)
├── load.py        # Load: save to CSV and SQLite
├── main.py         # Orchestrates the pipeline + benchmarks threaded vs sequential
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
# Default: scrape 10 pages with 10 threads, and benchmark against sequential
python main.py

# Customize page count / thread count
python main.py --pages 20 --threads 15

# Skip the sequential benchmark (faster, just run the pipeline)
python main.py --pages 20 --threads 15 --skip-benchmark
```

## Sample output

```
=== Multithreaded ETL Pipeline (10 pages, 10 threads) ===

[EXTRACT] Running multithreaded scrape...
[EXTRACT] Multithreaded: 200 products in 0.85s

[EXTRACT] Running sequential scrape for comparison...
[EXTRACT] Sequential: 200 products in 4.92s

[BENCHMARK] Multithreading was 5.8x faster (4.92s -> 0.85s)

[TRANSFORM] 200 raw records -> 200 clean records (0 dropped as duplicates/incomplete)
[LOAD] Saved 200 rows -> products.csv
[LOAD] Saved 200 rows -> products.db (table: products)
```

*(Actual speedup will vary based on your network and the number of threads —
run it yourself and use your real numbers on your resume instead of an
estimate.)*

## What each layer does

- **Extract** (`scraper.py`): fetches catalogue pages and parses out raw
  product name, price, availability, and star rating using BeautifulSoup
  CSS selectors.
- **Transform** (`transform.py`): converts `"£51.77"` → `51.77` (float),
  `"In stock (22 available)"` → `in_stock=True, stock_count=22`, maps
  star-rating words (`"Three"`) to integers, drops incomplete rows, and
  removes duplicate products.
- **Load** (`load.py`): writes the cleaned DataFrame to `products.csv` and
  a `products.db` SQLite database (swap `sqlite3` for a SQLAlchemy engine
  string to point this at Postgres/MySQL instead).

## Extending this for your resume

- Point `BASE_URL` in `scraper.py` at a different site's catalogue pages
  and adjust the CSS selectors in `parse_products()` to match its HTML.
- Add retry logic with `tenacity` or manual backoff for flaky network calls.
- Swap SQLite for Postgres in `load.py` for a "real" database integration.
- Add logging (`logging` module) instead of `print()` for production-style
  output.
