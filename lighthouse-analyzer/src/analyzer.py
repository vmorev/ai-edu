"""
Lighthouse analyzer module - runs mobile and desktop audits on URLs.
"""

import subprocess
import json
import tempfile
import os
from typing import Dict, List, Any, Optional
from tqdm import tqdm


def run_lighthouse(url: str, device: str = 'mobile', timeout: int = 120) -> Optional[Dict]:
    """Run Lighthouse for a specific device type."""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_path = f.name

        cmd = [
            'lighthouse',
            url,
            '--output=json',
            f'--output-path={output_path}',
            '--chrome-flags=--headless --no-sandbox --disable-gpu',
            '--quiet',
            '--only-categories=performance,accessibility,best-practices,seo'
        ]

        # Add desktop-specific flags
        if device == 'desktop':
            cmd.extend([
                '--form-factor=desktop',
                '--screenEmulation.disabled'
            ])

        subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

        if os.path.exists(output_path):
            with open(output_path, 'r') as f:
                result = json.load(f)
            os.unlink(output_path)
            return result
        return None

    except subprocess.TimeoutExpired:
        return None
    except Exception as e:
        print(f"  Error ({device}): {e}")
        return None
    finally:
        if 'output_path' in locals() and os.path.exists(output_path):
            os.unlink(output_path)


def parse_result(result: Dict, url: str) -> Dict[str, Any]:
    """Parse Lighthouse JSON result."""
    categories = result.get('categories', {})
    audits = result.get('audits', {})

    scores = {
        'performance': int((categories.get('performance', {}).get('score') or 0) * 100),
        'accessibility': int((categories.get('accessibility', {}).get('score') or 0) * 100),
        'best-practices': int((categories.get('best-practices', {}).get('score') or 0) * 100),
        'seo': int((categories.get('seo', {}).get('score') or 0) * 100),
    }

    # Core Web Vitals
    metrics = {}
    metric_ids = {
        'largest-contentful-paint': 'LCP',
        'total-blocking-time': 'TBT',
        'cumulative-layout-shift': 'CLS',
        'first-contentful-paint': 'FCP',
        'speed-index': 'SI',
        'interactive': 'TTI',
    }

    for audit_id, short_name in metric_ids.items():
        audit = audits.get(audit_id, {})
        metrics[short_name] = {
            'value': audit.get('numericValue'),
            'displayValue': audit.get('displayValue', 'N/A'),
            'score': audit.get('score'),
        }

    # Issues
    issues = []
    for audit_id, audit in audits.items():
        score = audit.get('score')
        if score is not None and score < 1:
            details = audit.get('details', {})
            savings = None
            if details.get('overallSavingsMs'):
                savings = f"{details['overallSavingsMs']:.0f}ms"
            elif details.get('overallSavingsBytes'):
                savings = f"{details['overallSavingsBytes'] / 1024:.1f}KB"

            issues.append({
                'id': audit_id,
                'title': audit.get('title', audit_id),
                'description': audit.get('description', ''),
                'score': score,
                'displayValue': audit.get('displayValue', ''),
                'savings': savings,
            })

    issues.sort(key=lambda x: x['score'] if x['score'] is not None else 0)

    # Opportunities
    opportunities = []
    opp_ids = [
        'render-blocking-resources', 'unused-css-rules', 'unused-javascript',
        'modern-image-formats', 'uses-optimized-images', 'uses-text-compression',
        'server-response-time', 'redirects',
    ]

    for audit_id in opp_ids:
        audit = audits.get(audit_id, {})
        if audit.get('score') is not None and audit.get('score') < 1:
            details = audit.get('details', {})
            savings_ms = details.get('overallSavingsMs', 0)
            savings_bytes = details.get('overallSavingsBytes', 0)
            if savings_ms > 0 or savings_bytes > 0:
                opportunities.append({
                    'title': audit.get('title', audit_id),
                    'savingsMs': savings_ms,
                    'savingsBytes': savings_bytes,
                })

    opportunities.sort(key=lambda x: x['savingsMs'], reverse=True)

    # Diagnostics
    diagnostics = []
    diag_ids = ['dom-size', 'bootup-time', 'mainthread-work-breakdown', 'third-party-summary']

    for audit_id in diag_ids:
        audit = audits.get(audit_id, {})
        if audit.get('displayValue'):
            diagnostics.append({
                'title': audit.get('title', audit_id),
                'displayValue': audit.get('displayValue', ''),
            })

    return {
        'url': url,
        'scores': scores,
        'metrics': metrics,
        'issues': issues[:15],
        'opportunities': opportunities[:5],
        'diagnostics': diagnostics,
    }


def analyze_url(url: str, timeout: int = 120) -> Optional[Dict[str, Any]]:
    """Run both mobile and desktop audits on a URL."""
    result = {'url': url, 'mobile': None, 'desktop': None}

    # Mobile audit
    mobile_raw = run_lighthouse(url, 'mobile', timeout)
    if mobile_raw:
        result['mobile'] = parse_result(mobile_raw, url)

    # Desktop audit
    desktop_raw = run_lighthouse(url, 'desktop', timeout)
    if desktop_raw:
        result['desktop'] = parse_result(desktop_raw, url)

    if result['mobile'] or result['desktop']:
        return result
    return None


def analyze_urls(urls: List[str], timeout: int = 120) -> List[Dict[str, Any]]:
    """Run mobile and desktop audits on multiple URLs."""
    results = []

    print(f"\nAnalyzing {len(urls)} URLs (mobile + desktop)...\n")

    for url in tqdm(urls, desc="Progress", unit="page"):
        result = analyze_url(url, timeout)
        if result:
            results.append(result)
            # Show summary
            mobile_avg = desktop_avg = 0
            if result['mobile']:
                mobile_avg = sum(result['mobile']['scores'].values()) / 4
            if result['desktop']:
                desktop_avg = sum(result['desktop']['scores'].values()) / 4
            tqdm.write(f"  {url[:40]}... M:{mobile_avg:.0f} D:{desktop_avg:.0f}")
        else:
            tqdm.write(f"  {url[:40]}... FAILED")

    return results


if __name__ == '__main__':
    test_url = 'https://www.lexus.com.sa/en/'
    print(f"Testing: {test_url}\n")

    result = analyze_url(test_url)

    if result:
        for device in ['mobile', 'desktop']:
            data = result.get(device)
            if data:
                print(f"\n{device.upper()}:")
                print(f"  Scores: {data['scores']}")
                print(f"  LCP: {data['metrics']['LCP']['displayValue']}")
