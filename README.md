# 🌮 AppSumo Stealth Scraper

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/DrissionPage-Anti--Bot-success.svg" alt="DrissionPage">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen.svg" alt="Status">
</p>

An advanced, bot-proof web scraper designed to extract product reviews and Q&A threads from AppSumo. 

Unlike standard `requests` or `Selenium` scripts that get instantly blocked by Cloudflare's 403 Forbidden errors, this architecture uses the **Chrome DevTools Protocol (CDP)** via `DrissionPage` to natively bypass strict WAF and CAPTCHA loops without throwing headless detection flags.

## 🚀 Features
- **True Browser Stealth**: Completely bypasses Cloudflare "Just a moment" checks.
- **Incremental Safesaves**: Writes to a WIP Excel file dynamically after every pagination tick—never lose your data to a crash.
- **Dynamic DOM Pagination**: Defeats truncated pagination variables by manually walking the DOM trees for active "Next" buttons.
- **Data Export**: Outputs a beautifully formatted, multi-sheet `.xlsx` file.

## 🛠️ Installation

```bash
git clone https://github.com/yourusername/appsumo-stealth-scraper.git
cd appsumo-stealth-scraper

# Install required dependencies
pip install -r requirements.txt
```

## 💻 Usage

Run the main scraper file. By default, it runs in a visible browser mode so you can verify Cloudflare bypasses. 

```bash
python appsumo_scraper.py
```

*Pro-tip: Once you verify it's working on your network, open `appsumo_scraper.py` and uncomment `co.set_argument('--headless')` to run it invisibly in the background.*

## 📂 Output Format
The resulting `appsumo_reviews_questions_final.xlsx` file contains 3 tabs:
1. **Reviews:** Product name, Reviewer ID, Rating, Date, Text Body, and Founder Reply flags.
2. **Questions:** Asker ID, Date, Question Body, Answer Body.
3. **Summary:** Aggregate count of reviews and questions scraped per product.

---
*Disclaimer: This repository is strictly for educational purposes and data analysis. Please respect AppSumo's Terms of Service and utilize polite delays between requests.*
