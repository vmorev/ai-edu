# Lighthouse Analyzer - AI Showcase

An educational showcase demonstrating how to build a complete website performance analyzer using AI-assisted development with just 3 simple prompts.

## Purpose

This showcase demonstrates:
- **Meta-prompting**: Using AI to generate its own task breakdown
- **Rapid development**: From zero to working tool in ~30 minutes
- **Real results**: Professional HTML report with actionable insights

## What It Does

The generated tool:
1. Discovers all pages from a website (sitemap or crawling)
2. Runs Lighthouse audits (mobile + desktop) on each page
3. Generates a detailed HTML report with:
   - Core Web Vitals (LCP, FCP, TBT, TTI, SI, CLS)
   - Performance scores across 4 categories
   - Issues with specific fix recommendations

## How to Use

1. Open `prompts.md`
2. Execute each prompt sequentially with an AI assistant
3. Generated code will be created in `work/` directory
4. Run the analyzer and open the HTML report

## Structure

```
lighthouse-analyzer/
├── README.md       # This file
├── prompts.md      # The 3 prompts to execute
├── .gitignore      # Ignores work/ directory
└── work/           # Generated code (gitignored)
    ├── src/
    └── reports/
```

## Prerequisites

- Python 3.8+
- Node.js (for Lighthouse CLI: `npm install -g lighthouse`)
- Chrome browser

## Target Audience

EPAM employees learning AI-assisted development techniques.

## Time Estimate

- Setup: 2 minutes
- Prompt execution: 20-30 minutes
- Demo run: 5 minutes (5 pages)

---

*Created for EPAM AI educational purposes*
