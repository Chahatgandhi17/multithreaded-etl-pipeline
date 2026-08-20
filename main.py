"""
main.py
-------
Orchestrates the full ETL pipeline and benchmarks sequential vs
multithreaded extraction so you have real numbers for your resume.

Usage:
    python main.py --pages 10 --threads 10
"""

import argparse
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from scraper import scrape_page
from transform import transform
from load import load_to_csv, load_to_sqlite


def run_sequential(num_pages: int) -> list[dict]:
    """Baseline: scrape pages one at a time."""
    all_products = []
    for page in range(1, num_pages + 1):
        all_products.extend(scrape_page(page))
    return all_products


def run_multithreaded(num_pages: int, max_workers: int) -> list[dict]:
    """Scrape pages concurrently using a thread pool.

    Threading (not multiprocessing) is the right tool here because
    scraping is I/O-bound (waiting on network requests), not CPU-bound --
    threads can overlap those waits instead of running one after another.
    """
    all_products = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(scrape_page, page): page for page in range(1, num_pages + 1)}
        for future in as_completed(futures):
            page = futures[future]
            try:
                all_products.extend(future.result())
            except Exception as e:
                print(f"[ERROR] Page {page} raised: {e}")
    return all_products


def main():
    parser = argparse.ArgumentParser(description="Multithreaded ETL demo (books.toscrape.com)")
    parser.add_argument("--pages", type=int, default=10, help="Number of catalogue pages to scrape")
    parser.add_argument("--threads", type=int, default=10, help="Number of worker threads")
    parser.add_argument("--skip-benchmark", action="store_true", help="Skip the sequential comparison run")
    args = parser.parse_args()

    print(f"=== Multithreaded ETL Pipeline ({args.pages} pages, {args.threads} threads) ===\n")

    # --- EXTRACT (multithreaded) ---
    print("[EXTRACT] Running multithreaded scrape...")
    start = time.perf_counter()
    threaded_products = run_multithreaded(args.pages, args.threads)
    threaded_time = time.perf_counter() - start
    print(f"[EXTRACT] Multithreaded: {len(threaded_products)} products in {threaded_time:.2f}s\n")

    # --- Optional benchmark against sequential baseline ---
    if not args.skip_benchmark:
        print("[EXTRACT] Running sequential scrape for comparison...")
        start = time.perf_counter()
        sequential_products = run_sequential(args.pages)
        sequential_time = time.perf_counter() - start
        print(f"[EXTRACT] Sequential: {len(sequential_products)} products in {sequential_time:.2f}s\n")

        speedup = sequential_time / threaded_time if threaded_time > 0 else 0
        print(f"[BENCHMARK] Multithreading was {speedup:.1f}x faster "
              f"({sequential_time:.2f}s -> {threaded_time:.2f}s)\n")

    # --- TRANSFORM ---
    print("[TRANSFORM] Cleaning data...")
    df = transform(threaded_products)
    print()

    # --- LOAD ---
    print("[LOAD] Saving results...")
    load_to_csv(df, "products.csv")
    load_to_sqlite(df, "products.db")

    print("\n=== Pipeline complete ===")
    print(df.head())


if __name__ == "__main__":
    main()
