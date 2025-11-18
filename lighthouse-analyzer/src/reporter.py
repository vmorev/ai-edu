"""
HTML report generator with mobile/desktop comparison.
"""

from typing import List, Dict, Any
from collections import Counter
from datetime import datetime


def get_score_color(score) -> str:
    if score is None:
        return '#999'
    if isinstance(score, float):
        score = int(score * 100)
    if score >= 90:
        return '#0cce6b'
    elif score >= 50:
        return '#ffa400'
    else:
        return '#ff4e42'


def get_metric_color(metric_name: str, value) -> str:
    if value is None:
        return '#999'
    thresholds = {
        'LCP': (2500, 4000), 'FCP': (1800, 3000), 'TBT': (200, 600),
        'TTI': (3800, 7300), 'SI': (3400, 5800), 'CLS': (0.1, 0.25),
    }
    if metric_name not in thresholds:
        return '#999'
    good, poor = thresholds[metric_name]
    if value <= good:
        return '#0cce6b'
    elif value <= poor:
        return '#ffa400'
    return '#ff4e42'


def generate_report(results: List[Dict[str, Any]], output_path: str, params: Dict) -> None:
    """Generate HTML report with mobile/desktop comparison."""
    if not results:
        print("No results to generate report")
        return

    # Calculate averages for mobile and desktop
    avg_mobile = {'performance': 0, 'accessibility': 0, 'best-practices': 0, 'seo': 0}
    avg_desktop = {'performance': 0, 'accessibility': 0, 'best-practices': 0, 'seo': 0}
    mobile_count = desktop_count = 0

    for result in results:
        if result.get('mobile'):
            for key in avg_mobile:
                avg_mobile[key] += result['mobile']['scores'].get(key, 0)
            mobile_count += 1
        if result.get('desktop'):
            for key in avg_desktop:
                avg_desktop[key] += result['desktop']['scores'].get(key, 0)
            desktop_count += 1

    for key in avg_mobile:
        if mobile_count:
            avg_mobile[key] = round(avg_mobile[key] / mobile_count)
        if desktop_count:
            avg_desktop[key] = round(avg_desktop[key] / desktop_count)

    # Aggregate issues
    issue_counter = Counter()
    issue_details = {}

    for result in results:
        for device in ['mobile', 'desktop']:
            data = result.get(device)
            if data:
                for issue in data.get('issues', []):
                    issue_id = issue['id']
                    issue_counter[issue_id] += 1
                    if issue_id not in issue_details:
                        issue_details[issue_id] = {'title': issue['title'], 'pages': []}
                    issue_details[issue_id]['pages'].append(result['url'])

    top_issues = issue_counter.most_common(10)

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Lighthouse Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 40px 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ text-align: center; color: white; margin-bottom: 40px; }}
        .header h1 {{ font-size: 2.5rem; margin-bottom: 10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }}
        .card {{ background: white; border-radius: 16px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); padding: 30px; margin-bottom: 30px; }}
        .card h2 {{ color: #333; margin-bottom: 20px; font-size: 1.4rem; border-bottom: 3px solid #667eea; padding-bottom: 10px; }}
        .card h3 {{ color: #444; margin: 15px 0 10px; font-size: 1rem; }}
        .params {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }}
        .param {{ padding: 10px 15px; background: #f0f0f0; border-radius: 8px; }}
        .param-label {{ font-size: 0.8rem; color: #666; }}
        .param-value {{ font-weight: bold; color: #333; }}
        .gauges {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 15px; }}
        .gauge {{ text-align: center; }}
        .gauge-circle {{ position: relative; width: 80px; height: 80px; margin: 0 auto 8px; }}
        .gauge-circle svg {{ transform: rotate(-90deg); }}
        .gauge-circle circle {{ fill: none; stroke-width: 6; }}
        .gauge-bg {{ stroke: #e0e0e0; }}
        .gauge-fill {{ stroke-linecap: round; }}
        .gauge-value {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 1.2rem; font-weight: bold; }}
        .gauge-label {{ font-size: 0.7rem; color: #666; }}
        .device-section {{ margin-bottom: 15px; }}
        .device-title {{ font-weight: bold; margin-bottom: 10px; padding: 5px 10px; background: #f0f0f0; border-radius: 4px; }}
        .issues-table {{ width: 100%; border-collapse: collapse; }}
        .issues-table th, .issues-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        .issues-table th {{ background: #f8f9fa; font-weight: 600; }}
        .issue-count {{ background: #ff4e42; color: white; padding: 4px 10px; border-radius: 20px; font-size: 0.8rem; font-weight: bold; }}
        .page-card {{ border: 1px solid #e0e0e0; border-radius: 12px; margin-bottom: 20px; overflow: hidden; }}
        .page-header {{ padding: 15px 20px; background: #f8f9fa; border-bottom: 1px solid #e0e0e0; }}
        .page-url {{ font-weight: 600; word-break: break-all; }}
        .page-body {{ display: grid; grid-template-columns: 1fr 1fr; }}
        .device-col {{ padding: 15px; }}
        .device-col:first-child {{ border-right: 1px solid #e0e0e0; }}
        .device-label {{ font-weight: bold; margin-bottom: 10px; text-align: center; padding: 5px; background: #667eea; color: white; border-radius: 4px; }}
        .scores-row {{ display: flex; gap: 5px; flex-wrap: wrap; margin-bottom: 10px; }}
        .score-badge {{ padding: 4px 8px; border-radius: 4px; font-size: 0.75rem; font-weight: bold; color: white; }}
        .metrics-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }}
        .metric-box {{ padding: 8px; background: #f8f9fa; border-radius: 6px; text-align: center; border-left: 3px solid; }}
        .metric-value {{ font-size: 0.9rem; font-weight: bold; }}
        .metric-label {{ font-size: 0.65rem; color: #666; }}
        .opp-item {{ padding: 8px; background: #fff3cd; border-radius: 4px; margin-bottom: 5px; border-left: 3px solid #ffa400; display: flex; justify-content: space-between; font-size: 0.8rem; }}
        .opp-savings {{ color: #0cce6b; font-weight: bold; }}
        .diag-item {{ padding: 6px 8px; background: #f8f9fa; border-radius: 4px; margin-bottom: 4px; display: flex; justify-content: space-between; font-size: 0.75rem; }}
        .issue-item {{ padding: 6px 8px; background: #fff5f5; border-radius: 4px; margin-bottom: 4px; border-left: 3px solid #ff4e42; font-size: 0.75rem; }}
        .footer {{ text-align: center; color: white; opacity: 0.8; padding: 20px; font-size: 0.9rem; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Lighthouse Performance Report</h1>
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
        </div>

        <div class="card">
            <h2>Analysis Parameters</h2>
            <div class="params">
                <div class="param">
                    <div class="param-label">Base URL</div>
                    <div class="param-value">{params.get('url', 'N/A')}</div>
                </div>
                <div class="param">
                    <div class="param-label">Pages Analyzed</div>
                    <div class="param-value">{len(results)} of {params.get('total_urls', 'N/A')}</div>
                </div>
                <div class="param">
                    <div class="param-label">Max Pages</div>
                    <div class="param-value">{params.get('max_pages', 'N/A')}</div>
                </div>
                <div class="param">
                    <div class="param-label">Timeout</div>
                    <div class="param-value">{params.get('timeout', 'N/A')}s</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>Executive Summary</h2>
            <div class="device-section">
                <div class="device-title">Mobile Averages</div>
                <div class="gauges">
'''

    # Mobile gauges
    for cat, score in avg_mobile.items():
        color = get_score_color(score)
        circ = 226.195
        dash = (score / 100) * circ
        html += f'''
                    <div class="gauge">
                        <div class="gauge-circle">
                            <svg width="80" height="80" viewBox="0 0 80 80">
                                <circle class="gauge-bg" cx="40" cy="40" r="36"/>
                                <circle class="gauge-fill" cx="40" cy="40" r="36" stroke="{color}" style="stroke-dasharray: {dash} {circ}"/>
                            </svg>
                            <div class="gauge-value" style="color: {color}">{score}</div>
                        </div>
                        <div class="gauge-label">{cat.replace('-', ' ').title()}</div>
                    </div>
'''

    html += '''
                </div>
            </div>
            <div class="device-section">
                <div class="device-title">Desktop Averages</div>
                <div class="gauges">
'''

    # Desktop gauges
    for cat, score in avg_desktop.items():
        color = get_score_color(score)
        circ = 226.195
        dash = (score / 100) * circ
        html += f'''
                    <div class="gauge">
                        <div class="gauge-circle">
                            <svg width="80" height="80" viewBox="0 0 80 80">
                                <circle class="gauge-bg" cx="40" cy="40" r="36"/>
                                <circle class="gauge-fill" cx="40" cy="40" r="36" stroke="{color}" style="stroke-dasharray: {dash} {circ}"/>
                            </svg>
                            <div class="gauge-value" style="color: {color}">{score}</div>
                        </div>
                        <div class="gauge-label">{cat.replace('-', ' ').title()}</div>
                    </div>
'''

    html += '''
                </div>
            </div>
        </div>

        <div class="card">
            <h2>Top Issues</h2>
            <table class="issues-table">
                <thead><tr><th>Issue</th><th>Occurrences</th></tr></thead>
                <tbody>
'''

    for issue_id, count in top_issues:
        title = issue_details[issue_id]['title']
        html += f'<tr><td><strong>{title}</strong></td><td><span class="issue-count">{count}</span></td></tr>\n'

    html += '''
                </tbody>
            </table>
        </div>

        <div class="card">
            <h2>Detailed Page Analysis</h2>
'''

    # Per-page cards
    for result in results:
        html += f'''
            <div class="page-card">
                <div class="page-header">
                    <div class="page-url">{result['url']}</div>
                </div>
                <div class="page-body">
'''

        for device in ['mobile', 'desktop']:
            data = result.get(device)
            html += f'<div class="device-col"><div class="device-label">{device.title()}</div>'

            if data:
                # Scores
                html += '<div class="scores-row">'
                for cat, score in data['scores'].items():
                    color = get_score_color(score)
                    html += f'<span class="score-badge" style="background:{color}">{cat[0].upper()}:{score}</span>'
                html += '</div>'

                # Metrics
                html += '<div class="metrics-grid">'
                for key in ['LCP', 'FCP', 'TBT', 'TTI', 'SI', 'CLS']:
                    m = data['metrics'].get(key, {})
                    val = m.get('value')
                    disp = m.get('displayValue', 'N/A')
                    color = get_metric_color(key, val)
                    html += f'<div class="metric-box" style="border-color:{color}"><div class="metric-value" style="color:{color}">{disp}</div><div class="metric-label">{key}</div></div>'
                html += '</div>'

                # Opportunities
                if data.get('opportunities'):
                    html += '<h3>Opportunities</h3>'
                    for opp in data['opportunities'][:3]:
                        sav = f"{opp['savingsMs']:.0f}ms" if opp['savingsMs'] else f"{opp['savingsBytes']/1024:.0f}KB"
                        html += f'<div class="opp-item"><span>{opp["title"][:30]}</span><span class="opp-savings">{sav}</span></div>'

                # Diagnostics
                if data.get('diagnostics'):
                    html += '<h3>Diagnostics</h3>'
                    for diag in data['diagnostics'][:3]:
                        html += f'<div class="diag-item"><span>{diag["title"][:25]}</span><span>{diag["displayValue"]}</span></div>'

                # Issues
                if data.get('issues'):
                    html += '<h3>Issues</h3>'
                    for issue in data['issues'][:5]:
                        html += f'<div class="issue-item">{issue["title"][:40]}</div>'
            else:
                html += '<p style="color:#999;text-align:center;padding:20px;">Failed</p>'

            html += '</div>'

        html += '</div></div>'

    html += '''
        </div>
        <div class="footer">
            <p>Generated by Lighthouse Analyzer</p>
        </div>
    </div>
</body>
</html>
'''

    with open(output_path, 'w') as f:
        f.write(html)
    print(f"\nReport generated: {output_path}")
