# Lighthouse Analyzer - Prompts Sequence

Execute these 3 prompts sequentially to build a complete website performance analyzer.

## Setup

Before starting, create the work directory:
```bash
mkdir -p work/src work/reports
cd work
python -m venv venv
source venv/bin/activate
```

---

## Prompt 1: URL Discovery

```
Create work/src/sitemap.py that discovers all page URLs from a website. Implement two methods:
1. get_urls_from_sitemap(url) - parse XML sitemap, handle sitemap index files recursively
2. get_urls_from_crawl(base_url) - fallback when sitemap fails: fetch homepage, extract all internal links matching /en/* pattern, return unique URLs

Main function get_urls(base_url) should try sitemap first, if it returns empty or fails, use crawl method. Also create work/src/requirements.txt with: requests, beautifulsoup4, lxml, tqdm.
```

---

## Prompt 2: Lighthouse Analyzer

```
Create work/src/analyzer.py that runs Lighthouse CLI on URLs. For each URL, run BOTH mobile and desktop audits:
- Mobile: lighthouse URL --output=json --chrome-flags="--headless" (default is mobile)
- Desktop: lighthouse URL --output=json --chrome-flags="--headless" --form-factor=desktop --screenEmulation.disabled

Parse JSON results and extract for each device:
1. Scores for performance, accessibility, best-practices, SEO (0-100)
2. Core Web Vitals: LCP, TBT, CLS, FCP, TTI, Speed Index with display values
3. Combined list of all failed audits and opportunities as "issues", each containing:
   - Title and description
   - Potential savings (ms or KB)
   - Impact score
   - How to identify (what to look for in code/network)
   - How to fix (specific actionable steps)

For "how to fix", map common audit IDs to specific recommendations:
- render-blocking-resources: "Defer non-critical CSS/JS, use async/defer attributes, inline critical CSS"
- unused-javascript: "Use code splitting, tree shaking, remove dead code, lazy load modules"
- unused-css-rules: "Remove unused selectors, use PurgeCSS, split CSS per route"
- uses-optimized-images: "Compress with WebP/AVIF, use responsive images, lazy load below-fold"
- server-response-time: "Use CDN, optimize database queries, enable caching, upgrade hosting"
- dom-size: "Virtualize long lists, lazy load content, simplify DOM structure"
- bootup-time: "Reduce JS payload, defer non-critical scripts, use web workers"
- largest-contentful-paint: "Preload LCP image, optimize server response, use CDN for assets"
- cumulative-layout-shift: "Set explicit dimensions on images/videos, avoid inserting content above existing"

Return dict with 'mobile' and 'desktop' keys. Show progress bar. Handle timeouts gracefully.
```

---

## Prompt 3: HTML Report Generator

```
Create work/src/reporter.py that generates a beautiful single-file HTML report from Lighthouse results. Include:

1) Report Header: show analysis parameters (base URL, pages analyzed, date/time, timeout settings)

2) Executive Summary: stat boxes + animated circular gauges for all 4 categories (show both mobile and desktop averages)

3) Top 10 Issues table with issue name, total occurrences, and potential savings sum

4) Detailed Per-Page Analysis cards, each containing:
   - URL header
   - Two columns: Mobile results | Desktop results
   - Each column shows:
     * Score badges for all categories
     * Core Web Vitals grid (LCP, FCP, TBT, TTI, SI, CLS) with color-coded values
     * Issues & Recommendations section - unified list combining all problems, each showing:
       - Issue title
       - Potential savings (e.g., "Save 1.2s" or "Save 150KB")
       - How to identify the issue
       - How to fix it (specific steps)

Use modern CSS: gradients, shadows, color-coded metrics (green >90, orange 50-90, red <50). Make the "how to fix" section expandable/collapsible for cleaner UI.

Create work/src/main.py that orchestrates: get URLs from base URL, analyze with Lighthouse (mobile + desktop), generate report in work/reports/report.html. Support CLI arguments: --max-pages (default 5), --url, --timeout. Print total URLs found and how many will be analyzed. Pass all parameters to reporter to display in report header.
```

---

## Running

After executing all prompts:
```bash
pip install -r work/src/requirements.txt
python work/src/main.py --max-pages 5
open work/reports/report.html
```
