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

## Personal Learning Notes

1. **Defeating anti-bot protections in scraping**

I learned why requests often gets blocked by modern sites.

_**Tools like Cloudflare can detect traditional scraper behavior fast and return 403 Forbidden. A better workaround was using DrissionPage with Chrome DevTools Protocol (CDP)**._

Since it controls a real Chrome browser instead of behaving like a basic bot script, it blends in far better and can bypass some anti-bot protections more reliably than older automation approaches.
**

I also learned a practical reliability lesson here: when a script runs long loops over the network, save progress incrementally, writing updates into a WIP.xlsx backup file during the run is much safer than waiting until the end and losing everything from one crash.

2. **Rapid prototyping and deployment**

I learned that _**static apps can be deployed very quickly from the terminal using Surge**._

_npx surge ./dist_

_**One catch: Surge’s default random domain names can collide with older existing projects.**_

The safer habit is to always set a custom domain explicitly.

_npx surge ./dist --domain your-project-name.surge.sh_

That gives a clean deployment target and avoids weird naming conflicts.

3. **Git and GitHub architecture**

I reinforced a simple but important mental model: _**a GitHub repository is just the remote version of a local project folder. git push sends local files into that remote repo.**_

I also learned why initial repo setup matters. If I create a GitHub repo with a README or .gitignore already added on GitHub, that creates a separate starting history. Then when I try to push my local project, Git may block it because the histories don’t match. If the project already exists locally, the clean move is to create the GitHub repo empty.

_**Another practical lesson: GitHub no longer allows normal account passwords for terminal authentication. For CLI access, I need to generate and use a Personal Access Token (PAT) instead.**_

Core takeaway

The bigger pattern from today was this: understand the failure point, find the architectural reason behind it, and build the safer workflow next time.



---
*Disclaimer: This repository is strictly for educational purposes and data analysis. Please respect AppSumo's Terms of Service and utilize polite delays between requests.*

