"""
URL Discovery module - discovers page URLs from a website.
Supports sitemap parsing and web crawling fallback.
"""

import requests
from bs4 import BeautifulSoup
from typing import List
from urllib.parse import urljoin, urlparse


def get_urls_from_sitemap(sitemap_url: str, timeout: int = 30) -> List[str]:
    """Parse XML sitemap, handle sitemap index files recursively."""
    urls = []

    try:
        response = requests.get(sitemap_url, timeout=timeout, headers={
            'User-Agent': 'Mozilla/5.0 (compatible; LighthouseAnalyzer/1.0)'
        })
        response.raise_for_status()

        content_type = response.headers.get('Content-Type', '')
        if 'xml' not in content_type and '<?xml' not in response.text[:100]:
            return []

        soup = BeautifulSoup(response.content, 'lxml-xml')

        sitemaps = soup.find_all('sitemap')
        if sitemaps:
            for sitemap in sitemaps:
                loc = sitemap.find('loc')
                if loc and loc.text:
                    child_urls = get_urls_from_sitemap(loc.text.strip(), timeout)
                    urls.extend(child_urls)
        else:
            url_elements = soup.find_all('url')
            for url_elem in url_elements:
                loc = url_elem.find('loc')
                if loc and loc.text:
                    urls.append(loc.text.strip())

    except Exception as e:
        print(f"Error with sitemap {sitemap_url}: {e}")

    return urls


def get_urls_from_crawl(base_url: str, timeout: int = 30) -> List[str]:
    """Fallback: fetch homepage, extract all internal links matching /en/* pattern."""
    urls = set()
    parsed = urlparse(base_url)
    domain = f"{parsed.scheme}://{parsed.netloc}"

    start_pages = [f"{domain}/en/", f"{domain}/"]

    for start_page in start_pages:
        try:
            response = requests.get(start_page, timeout=timeout, headers={
                'User-Agent': 'Mozilla/5.0 (compatible; LighthouseAnalyzer/1.0)'
            })
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            for link in soup.find_all('a', href=True):
                href = link['href']
                if href.startswith('/'):
                    href = urljoin(domain, href)
                if href.startswith(domain) and '/en/' in href:
                    clean_url = href.split('?')[0].split('#')[0]
                    if not any(x in clean_url for x in ['javascript:', 'mailto:', 'tel:']):
                        urls.add(clean_url)

        except Exception as e:
            print(f"Error crawling {start_page}: {e}")

    return sorted(list(urls))


def get_urls(base_url: str) -> List[str]:
    """Try sitemap first, fallback to crawling."""
    parsed = urlparse(base_url)
    domain = f"{parsed.scheme}://{parsed.netloc}"

    sitemap_locations = [
        f"{domain}/sitemap.xml",
        f"{domain}/sitemap_index.xml",
    ]

    for sitemap_url in sitemap_locations:
        print(f"Trying sitemap: {sitemap_url}")
        urls = get_urls_from_sitemap(sitemap_url)
        if urls:
            print(f"Found {len(urls)} URLs from sitemap")
            return urls

    print("No sitemap found, crawling homepage...")
    urls = get_urls_from_crawl(base_url)
    print(f"Found {len(urls)} URLs from crawling")
    return urls


if __name__ == '__main__':
    urls = get_urls('https://www.lexus.com.sa')
    print(f"\nTotal: {len(urls)} URLs")
    for url in urls[:10]:
        print(f"  - {url}")
