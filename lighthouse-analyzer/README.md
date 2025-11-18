# Lighthouse Analyzer - AI Showcase

## Overview

This showcase demonstrates how to use AI (LLM) to build a complete website performance analyzer in just 3-4 simple prompts. The tool:

1. Discovers all pages from a website's sitemap
2. Runs Lighthouse audits on each page
3. Generates a comprehensive HTML report with:
   - Executive summary with animated score gauges
   - Core Web Vitals (LCP, FCP, TBT, TTI, SI, CLS)
   - Top issues across all pages
   - Detailed per-page analysis with opportunities and diagnostics

**Target site**: http://lexus.com.sa

## Wow Factor

- **Meta-prompting**: AI generates its own task breakdown
- **Speed**: From zero to working tool in ~15 minutes
- **Real results**: Professional HTML report with visual gauges and actionable insights
- **Simplicity**: Each prompt is 1-3 sentences

## Prerequisites

- Python 3.8+
- Node.js (for Lighthouse CLI)
- Chrome browser

## Quick Start

```bash
# Install Lighthouse CLI globally
npm install -g lighthouse

# Setup Python environment
cd lighthouse-analyzer
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r src/requirements.txt

# Run the analyzer (default: 10 pages)
python src/main.py

# Or specify max pages
python src/main.py --max-pages 5

# Analyze a different site
python src/main.py --url https://example.com --max-pages 10
```

## Structure

```
lighthouse-analyzer/
├── README.md           # This file
├── prompts.md          # Tested prompts sequence (the showcase)
├── src/                # Generated Python code
│   ├── main.py         # Entry point
│   ├── sitemap.py      # Sitemap parser
│   ├── analyzer.py     # Lighthouse runner
│   ├── reporter.py     # HTML report generator
│   └── requirements.txt
└── reports/            # Generated reports
```

## Report Highlights

The generated report includes:

- **Executive Summary**: Pages analyzed, overall score, performance score, common issues count
- **Score Gauges**: Animated circular gauges for Performance, Accessibility, Best Practices, SEO
- **Top Issues**: Table showing most common issues across all pages
- **Per-Page Details**:
  - Score badges for all 4 categories
  - Core Web Vitals with color-coded thresholds (LCP, FCP, TBT, TTI, SI, CLS)
  - Opportunities with potential savings (e.g., "Save 1200ms")
  - Diagnostics (DOM size, main thread work, etc.)
  - Prioritized issues to address

## For Presenters

1. Open `prompts.md` - this is your script
2. Execute each prompt in sequence
3. Show results after each step
4. Final reveal: open the generated HTML report
5. Highlight: Color-coded metrics, actionable opportunities, per-page diagnostics

## Time Estimate

- Setup: 2 minutes
- Prompt execution: 15-20 minutes
- Demo & discussion: 10 minutes

---

*Created as an AI-assisted development showcase for EPAM educational purposes*
