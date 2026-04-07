# Project Origin & Details

## Why I Built This
This tool was born out of necessity. A good friend of mine was preparing to launch a campaign on AppSumo and wanted to do deep market research on their competitors who had previously launched similar campaigns. We needed to analyze what real users were saying: what features they loved, what bugs frustrated them, and what questions they consistently asked the founders prior to purchasing.

I initially tried to pull the data programmatically, but quickly hit a brick wall. AppSumo uses aggressive WAF protections like Cloudflare. Standard scraping bots and scripts are instantly hit with a `403 Forbidden` error or get stuck in endless CAPTCHA loops.

To actually get the data we needed, I engineered a scraper that routes through the Chrome DevTools Protocol (CDP) via `DrissionPage`. This entirely bypassed the bot-detection flags, allowing the scraper to negotiate the page exactly like a human user. 

**The result?** A flawless, unblocked scrape that successfully returned over 750 unique reviews and Q&A interactions across their competitors' campaigns.

I am open-sourcing this template so that any founder prepping for an AppSumo launch can easily conduct the same level of competitor research. 

---

## Product Requirement Document (PRD)

### Objective
Provide a robust, open-source template for founders and marketers to conduct competitor research on AppSumo campaigns without hitting bot protections or needing advanced proxies.

### Target Audience
- Startup founders prepping for an AppSumo launch
- Product Managers conducting competitor analysis
- Data analysts researching software sentiment on lifetime-deal platforms

### Core Requirements
1. **Bot Avoidance**: Must reliably bypass Cloudflare / PerimeterX challenges natively to ensure continuous scraping.
2. **Templated Input**: Users must be able to simply paste a list of target AppSumo URL slugs into the script. No coding required.
3. **Comprehensive Extraction**: Must extract both Reviews (including Star Ratings and Founder Replies) and Questions (including Asker, Dates, and Answer bodies).
4. **Data Safety**: Must incrementally push output data to the disk to prevent total data loss if the internet connection drops mid-scrape.
5. **Accessible Output**: Needs to generate a richly-formatted Excel file (.xlsx) that can be instantly read and filtered by non-technical stakeholders.
