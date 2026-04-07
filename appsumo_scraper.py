import time
import re
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# The most robust solution: DrissionPage controls an actual Chromium browser via CDP 
# (Chrome DevTools Protocol) bypassing standard Selenium bot-checks.
from DrissionPage import ChromiumPage, ChromiumOptions

PRODUCTS = [
    "xinterview",
    "hirevire",
    "qpage-2020",
    "cvviz-ats",
    "gohire",
    "recooty",
    "vidbites-video-pre-screening-for-recruiting-and-hiring",
    "interviewerai-video-interview-software-plus-exclusive",
    "tapflow",
    "petrova-ai",
    "easyjobs",
    "pyjamahr",
]

BASE = "https://appsumo.com/products"

# Human-like delay
DELAY = 2.0 


def setup_browser():
    """Initializes the browser in a highly stealthy state."""
    co = ChromiumOptions()
    # Uncomment next line to run headlessly (in background). 
    # For now, it's beneficial to watch the browser so you can confirm there are no CAPTCHAs.
    # co.set_argument('--headless') 
    
    # Randomizations and sandbox disabling for better stability
    co.set_argument('--no-sandbox')
    co.set_argument('--disable-dev-shm-usage')
    co.set_argument('--disable-blink-features=AutomationControlled')

    # If your IP ever gets blocked, just drop a rotating residential proxy here:
    # co.set_proxy('http://user:pass@ip:port')

    return ChromiumPage(co)


def fetch_page(page, url):
    """Fetch a page using the fully automated browser and return BeautifulSoup object."""
    try:
        page.get(url)
        # DrissionPage handles Cloudflare 5s challenges very well natively.
        # We wait slightly to allow NextJS/React data to render fully in the DOM.
        time.sleep(DELAY) 
        
        # Verify page actually loaded and didn't hit an infinite captcha
        html = page.html
        if "Just a moment..." in html or "cloudflare" in html.lower() and "captcha-bypass" not in html.lower():
             print(f"  [WARN] Hit Cloudflare challenge on {url}. Waiting extra 5 seconds...")
             time.sleep(5)
             html = page.html # Re-grab HTML to see if it passed

        return BeautifulSoup(html, "html.parser")
    except Exception as e:
        print(f"  Error fetching {url}: {e}")
    return None


def extract_reviews(soup, product_name):
    """Extract review data from a reviews page."""
    reviews = []
    
    text = soup.get_text(separator="\n", strip=True)
    lines = text.split("\n")

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        if "Showing" in line and "reviews" in line:
            i += 1
            continue

        date_match = re.search(
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s+\d{4}',
            line
        )
        if date_match:
            date_str = date_match.group(0)
            title = ""
            body = ""
            reviewer = ""
            rating = ""
            founder_replied = "No"

            for j in range(max(0, i - 10), i):
                l = lines[j].strip()
                if "taco" in l.lower() or "star" in l.lower():
                    rm = re.search(r'(\d+\.?\d*)\s*(taco|star)', l, re.I)
                    if rm:
                        rating = rm.group(1)
                
                if l and not any(skip in l.lower() for skip in
                                 ["verified", "deals bought", "member since",
                                  "taco", "star", "see detail"]):
                    if len(l) < 40 and l not in ["Founder Team", "PLUS"]:
                        reviewer = l

            for j in range(i + 1, min(len(lines), i + 30)):
                l = lines[j].strip()
                if not title and l and len(l) > 5 and l not in ["Read less", "Read more"]:
                    title = l
                elif title and not body and l and len(l) > 20:
                    body = l[:500] 
                    break
                if "Founder Team" in l:
                    founder_replied = "Yes"
                    break

            for j in range(i, min(len(lines), i + 40)):
                if "Founder Team" in lines[j]:
                    founder_replied = "Yes"
                    break

            if title or body:
                reviews.append({
                    "product": product_name,
                    "reviewer": reviewer,
                    "rating": rating,
                    "date": date_str,
                    "title": title,
                    "body": body,
                    "founder_replied": founder_replied,
                })
        i += 1

    return reviews


def extract_questions(soup, product_name):
    """Extract question data from a questions page."""
    questions = []
    text = soup.get_text(separator="\n", strip=True)

    if "No one has asked a question" in text:
        return questions

    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        date_match = re.search(
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s+\d{4}',
            line
        )
        if date_match and i > 0:
            date_str = date_match.group(0)
            question_text = ""
            answer_text = ""
            asker = ""

            for j in range(max(0, i - 10), i):
                l = lines[j].strip()
                if l and len(l) > 10 and "?" in l:
                    question_text = l[:500]
                elif l and len(l) < 30:
                    asker = l

            for j in range(i + 1, min(len(lines), i + 20)):
                l = lines[j].strip()
                if l and len(l) > 20 and l not in ["Read more", "Read less"]:
                    answer_text = l[:500]
                    break

            if question_text:
                questions.append({
                    "product": product_name,
                    "asker": asker,
                    "date": date_str,
                    "question": question_text,
                    "answer": answer_text,
                })
        i += 1

    return questions


def check_has_next_page(page_soup):
    """Robstly checks if there is a 'next' pagination button to prevent truncating issues."""
    # Appsumo might use aria-labels or specific text for the "next" button.
    # Searching for text "Next" or an SVG arrow generally works.
    # If the text approach above missed it, this ensures we keep fetching.
    pagination_divs = page_soup.find_all("div", class_=re.compile(r"pagination", re.I))
    
    for a in page_soup.find_all("a", href=True):
        if "next" in a.text.lower() or "page=" in a.get("href", ""):
            # Check if this anchor element looks like a 'next' button by scanning its text and svgs
            if 'disabled' in a.get('class', []) or a.get('disabled') is not None:
                continue
            if 'next' in a.get("aria-label", "").lower() or 'next' in a.text.lower():
                 return True
                 
    # Fallback to the original method as a safety net
    max_p = 1
    for a in page_soup.find_all("a", href=True):
        m = re.search(r'\?page=(\d+)', a["href"])
        if m:
             max_p = max(max_p, int(m.group(1)))
    return max_p


def scrape_all():
    all_reviews = []
    all_questions = []
    
    # Initialize our stealthy Chrome session
    print("Launching stealth browser via DrissionPage...")
    browser = setup_browser()

    try:
        for slug in PRODUCTS:
            name = slug.replace("-", " ").title()
            print(f"\n{'='*60}")
            print(f"Scraping: {name}")
            print(f"{'='*60}")

            # --- REVIEWS ---
            page_num = 1
            while True:
                reviews_url = f"{BASE}/{slug}/reviews/?page={page_num}" if page_num > 1 else f"{BASE}/{slug}/reviews/"
                print(f"  Fetching reviews page {page_num}...")
                
                soup = fetch_page(browser, reviews_url)
                if not soup:
                    break

                page_reviews = extract_reviews(soup, name)
                
                # If no reviews are extracted at all, we've likely hit the end or product has zero.
                if not page_reviews:
                    print("  No reviews found on this page. Stopping reviews pagination.")
                    break
                    
                all_reviews.extend(page_reviews)
                print(f"  Page {page_num}: {len(page_reviews)} reviews extracted")
                
                # Check pagination: check if next page link exists or we reached original max logic
                max_fallback = check_has_next_page(soup)
                
                if max_fallback is True or (isinstance(max_fallback, int) and page_num < max_fallback):
                   page_num += 1
                else:
                   break # No more pages

            # --- QUESTIONS ---
            page_num = 1
            while True:
                questions_url = f"{BASE}/{slug}/questions/?page={page_num}" if page_num > 1 else f"{BASE}/{slug}/questions/"
                print(f"  Fetching questions page {page_num}...")
                
                soup = fetch_page(browser, questions_url)
                if not soup:
                    break

                page_questions = extract_questions(soup, name)
                
                if not page_questions:
                    print("  No questions found on this page. Stopping questions pagination.")
                    break

                all_questions.extend(page_questions)
                print(f"  Page {page_num}: {len(page_questions)} questions extracted")
                
                # Check pagination to decide if we continue
                max_fallback = check_has_next_page(soup)
                
                if max_fallback is True or (isinstance(max_fallback, int) and page_num < max_fallback):
                   page_num += 1
                else:
                   break # No more pages
                   
                # Save data incrementally just in case we crash
                write_xlsx(all_reviews, all_questions, "appsumo_reviews_questions_WIP.xlsx")
                
    except Exception as e:
        print(f"\nFATAL CRASH: {e}")
        print("Saving whatever data we managed to scrape so far...")
    finally:
        browser.quit()

    return all_reviews, all_questions

# ... [write_xlsx remains identical to original script]
def write_xlsx(reviews, questions, filename="appsumo_reviews_questions_final.xlsx"):
    wb = Workbook()

    hfont = Font(bold=True, color="FFFFFF", name="Arial", size=10)
    hfill = PatternFill("solid", fgColor="2F5496")
    halign = Alignment(horizontal="center", vertical="center", wrap_text=True)
    dfont = Font(name="Arial", size=10)
    dalign = Alignment(vertical="top", wrap_text=True)
    thin = Side(style="thin", color="D9D9D9")
    border = Border(bottom=thin)

    # --- Reviews Tab ---
    ws = wb.active
    ws.title = "Reviews"
    rev_headers = ["Product", "Reviewer", "Rating", "Date", "Title", "Review Text", "Founder Replied"]

    for col, h in enumerate(rev_headers, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.font = hfont
        c.fill = hfill
        c.alignment = halign

    for r, rev in enumerate(reviews, 2):
        vals = [rev["product"], rev["reviewer"], rev["rating"], rev["date"],
                rev["title"], rev["body"], rev["founder_replied"]]
        for c, val in enumerate(vals, 1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.font = dfont
            cell.alignment = dalign
            cell.border = border

    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 16
    ws.column_dimensions['E'].width = 45
    ws.column_dimensions['F'].width = 80
    ws.column_dimensions['G'].width = 14
    
    if reviews:
        ws.auto_filter.ref = f"A1:G{len(reviews)+1}"
    ws.freeze_panes = "A2"

    # --- Questions Tab ---
    ws2 = wb.create_sheet("Questions")
    q_headers = ["Product", "Asker", "Date", "Question", "Answer"]

    for col, h in enumerate(q_headers, 1):
        c = ws2.cell(row=1, column=col, value=h)
        c.font = hfont
        c.fill = hfill
        c.alignment = halign

    for r, q in enumerate(questions, 2):
        vals = [q["product"], q["asker"], q["date"], q["question"], q["answer"]]
        for c, val in enumerate(vals, 1):
            cell = ws2.cell(row=r, column=c, value=val)
            cell.font = dfont
            cell.alignment = dalign
            cell.border = border

    ws2.column_dimensions['A'].width = 20
    ws2.column_dimensions['B'].width = 18
    ws2.column_dimensions['C'].width = 16
    ws2.column_dimensions['D'].width = 60
    ws2.column_dimensions['E'].width = 60
    if questions:
        ws2.auto_filter.ref = f"A1:E{len(questions)+1}"
    ws2.freeze_panes = "A2"

    # --- Summary Tab ---
    ws3 = wb.create_sheet("Summary")
    ws3.cell(row=1, column=1, value="Product").font = hfont
    ws3.cell(row=1, column=1).fill = hfill
    ws3.cell(row=1, column=2, value="Reviews Count").font = hfont
    ws3.cell(row=1, column=2).fill = hfill
    ws3.cell(row=1, column=3, value="Questions Count").font = hfont
    ws3.cell(row=1, column=3).fill = hfill

    products_seen = {}
    for rev in reviews:
        products_seen.setdefault(rev["product"], {"reviews": 0, "questions": 0})
        products_seen[rev["product"]]["reviews"] += 1
    for q in questions:
        products_seen.setdefault(q["product"], {"reviews": 0, "questions": 0})
        products_seen[q["product"]]["questions"] += 1

    for r, (prod, counts) in enumerate(sorted(products_seen.items()), 2):
        ws3.cell(row=r, column=1, value=prod).font = dfont
        ws3.cell(row=r, column=2, value=counts["reviews"]).font = dfont
        ws3.cell(row=r, column=3, value=counts["questions"]).font = dfont

    ws3.column_dimensions['A'].width = 30
    ws3.column_dimensions['B'].width = 16
    ws3.column_dimensions['C'].width = 16

    wb.save(filename)
    print(f"\nSaved to {filename}")


if __name__ == "__main__":
    print("AppSumo HR Deals Scraper - DrissionPage Robust Version")
    print("=" * 60)
    print(f"Scraping {len(PRODUCTS)} products...")
    print()

    reviews, questions = scrape_all()
    write_xlsx(reviews, questions, "appsumo_reviews_questions_final.xlsx")

    print("\nDone! Open appsumo_reviews_questions_final.xlsx to see results.")
