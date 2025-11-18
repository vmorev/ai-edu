#!/usr/bin/env python3
"""
Main entry point for Lighthouse Analyzer.
"""

import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sitemap import get_urls
from analyzer import analyze_urls
from reporter import generate_report


def main():
    parser = argparse.ArgumentParser(description='Lighthouse Website Analyzer')
    parser.add_argument('--max-pages', type=int, default=20,
                        help='Maximum pages to analyze (default: 20)')
    parser.add_argument('--url', type=str, default='https://www.lexus.com.sa',
                        help='Base URL to analyze')
    parser.add_argument('--timeout', type=int, default=180,
                        help='Timeout per page in seconds (default: 180)')
    args = parser.parse_args()

    OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'reports')
    OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'report.html')

    print("=" * 60)
    print("  LIGHTHOUSE ANALYZER (Mobile + Desktop)")
    print("=" * 60)

    # Step 1: Get URLs
    print(f"\n[1/3] Discovering URLs from {args.url}...")
    urls = get_urls(args.url)

    if not urls:
        print("No URLs found. Exiting.")
        return 1

    total_urls = len(urls)
    print(f"\nTotal URLs discovered: {total_urls}")

    if len(urls) > args.max_pages:
        print(f"Limiting to {args.max_pages} pages (use --max-pages to change)")
        urls = urls[:args.max_pages]

    print(f"URLs to analyze: {len(urls)}")

    # Step 2: Analyze
    print("\n[2/3] Running Lighthouse audits (mobile + desktop)...")
    results = analyze_urls(urls, timeout=args.timeout)

    if not results:
        print("No results. Exiting.")
        return 1

    print(f"\nSuccessfully analyzed {len(results)} pages")

    # Step 3: Generate report
    print("\n[3/3] Generating HTML report...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    params = {
        'url': args.url,
        'max_pages': args.max_pages,
        'timeout': args.timeout,
        'total_urls': total_urls,
    }

    generate_report(results, OUTPUT_FILE, params)

    print("\n" + "=" * 60)
    print("  ANALYSIS COMPLETE!")
    print("=" * 60)
    print(f"\nOpen: {os.path.abspath(OUTPUT_FILE)}")

    return 0


if __name__ == '__main__':
    sys.exit(main())
