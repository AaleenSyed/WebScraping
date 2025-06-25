from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd
import sys
import time
#pip freeze > requirements.txt
print(sys.version)
print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
print()
def accept_cookies(page):
    try:
        page.wait_for_selector("button:has-text('Accept all')", timeout=5000)
        page.click("button:has-text('Accept all')")
        print("Cookie banner accepted.")
    except Exception:
        print("No cookie banner found or timed out.")

def extract_headlines(soup, base_url, subdomains):
    headlines = []
    for tag in soup.find_all(["h2", "h3"]):
        text = tag.get_text(strip=True)
        parent_link = tag.find_parent('a') or tag.find('a')
        href = parent_link['href'] if parent_link and parent_link.has_attr('href') else ""
        if text and href:
            if href.startswith("http"):
                full_link = href
            elif href.startswith("/") and not href.startswith("/#"):
                full_link = f"{base_url}{href}"
            else:
                continue  # skip invalid links

            # Skip links that exactly match any base url for subdomains
            skip = False
            for ext in subdomains:
                check_url = f"https://ca.{ext}yahoo.com".rstrip("/")
                if full_link.rstrip("/") == check_url:
                    skip = True
                    break
            if skip:
                continue

            headlines.append({
                "NEWS": text,
                "LINK": f'=HYPERLINK("{full_link}", "{full_link}")',
                "Keyword": "tbd"
            })
    return headlines

def save_to_excel(headlines, filename='yahoo_headlines.xlsx'):
    df = pd.DataFrame(headlines)
    with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Headlines')
        workbook = writer.book
        worksheet = writer.sheets['Headlines']
        max_row, max_col = df.shape
        worksheet.add_table(0, 0, max_row, max_col - 1, {
            'columns': [{'header': col} for col in df.columns],
            'name': 'NewsTable',
            'style': 'Table Style Medium 2'
        })
    print(f"Saved to {filename}")

def yahoo_news():
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=False, slow_mo=2000)
    page = browser.new_page()
    base_url = "https://ca.finance.yahoo.com/"
    subdomains = ['', 'sports.', 'movies.', 'style.', 'finance.']

    page.goto(base_url)
    accept_cookies(page)

    soup = BeautifulSoup(page.content(), 'html.parser')
    headlines = extract_headlines(soup, base_url, subdomains)

    save_to_excel(headlines)

    page.screenshot(path="example.png")
    page.close()
    browser.close()
def print_tags(tags):
     print("-----------------------------")
     for i, tag in enumerate(tags, 1):
            text = tag.get_text(strip=True)
            if text:
                print(f"{i}. {text}")
     print("-----------------------------")


     
if __name__ == '__main__':
    yahoo_news()