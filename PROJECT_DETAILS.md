# Project Origin & Details

## The Story

I just scraped 750+ AppSumo reviews across multiple companies. No blocks. No 403 errors. Clean structured data.

Here's the thing — AppSumo is protected by Cloudflare, so traditional scrapers get shut down immediately. I built a scraper with Antigravity that gets around that, and it worked.

Why did I build this? A friend is running an AppSumo campaign soon and wanted to analyze reviews from similar companies before launch — what customers love, what they complain about, pricing sentiment, feature requests. The kind of intel that can shape your whole go-to-market.

The scraper pulls all public reviews from any AppSumo product page. 750 results and counting.

If you're running (or planning) an AppSumo campaign and want to do competitive research before you go live — I'm sharing the template.

All you need to do is plug in the AppSumo URLs of the companies you want to research. That's it.

*(Drop a comment or DM me and I'll send it over! 👇)*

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
