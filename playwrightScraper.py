"""Scrape Yahoo Finance Canada headlines, plus the news for each stock ticker, into Excel."""
import argparse
import re
import sys
import time
from urllib.parse import quote, urljoin

import pandas as pd
from bs4 import BeautifulSoup
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

# === Globals ===
base_url = "https://ca.finance.yahoo.com/"
stock_list = ['PLTR', 'NVDA', 'SOUN', 'BTC-USD']
columns = ["NEWS", "LINK", "Keyword"]
search_box = "input[id*='sbq'], input[placeholder*='Search']"
# Articles and videos look like /news/<slug>; section links like /quote/NVDA/news/ do not.
article_url = re.compile(r"/(news|video|articles|m)/[^/?#]+")


def dismiss_cookies(page):
    """Decline optional cookies, if Yahoo shows the banner (it depends on your region)."""
    try:
        page.locator("button:has-text('Reject all')").first.click(timeout=5000)
        print("Cookie banner dismissed.")
    except Exception:
        print("No cookie banner found.")


def extract_headlines(soup):
    headlines = []
    seen = set()
    for tag in soup.find_all(["h2", "h3"]):
        text = tag.get_text(strip=True)
        link = tag.find_parent('a') or tag.find('a')
        href = link.get('href') if link else None
        if not text or not href or not article_url.search(href):
            continue
        full_link = urljoin(base_url, href)
        if full_link in seen:
            continue
        seen.add(full_link)
        headlines.append({"NEWS": text, "LINK": full_link, "Keyword": "tbd"})
    return headlines


def sanitize_excel_name(name):
    # Table names only allow letters, digits and underscores
    return re.sub(r'\W', '_', name)


def save_to_excel(dfs_dict, filename='yahoo_headlines.xlsx'):
    """
    dfs_dict: dict of {sheet_name: dataframe}
    """
    # Headlines are untrusted text: never let one starting with "=" become a formula
    options = {'options': {'strings_to_formulas': False}}
    with pd.ExcelWriter(filename, engine='xlsxwriter', engine_kwargs=options) as writer:
        for sheet_name, df in dfs_dict.items():
            df.to_excel(writer, index=False, sheet_name=sheet_name)
            worksheet = writer.sheets[sheet_name]
            max_row, max_col = df.shape
            # A table needs at least one data row, even when there are no headlines
            worksheet.add_table(0, 0, max(max_row, 1), max_col - 1, {
                'columns': [{'header': col} for col in df.columns],
                'name': f"news_{sanitize_excel_name(sheet_name)}",
                'style': 'Table Style Medium 2'
            })
            for row, url in enumerate(df["LINK"], 1):
                worksheet.write_url(row, df.columns.get_loc("LINK"), url)
            longest = max(df["NEWS"].astype(str).map(len), default=0)
            worksheet.set_column(0, 0, min(max(longest, 4) + 5, 100))
            worksheet.set_column(1, 1, 60)
    print(f"Saved to {filename}")


def read_headlines(page):
    """Wait for the page to render its headlines, then extract them."""
    page.locator("a:has(h3), h3:has(a)").first.wait_for(timeout=15000)
    headlines = extract_headlines(BeautifulSoup(page.content(), 'html.parser'))
    if not headlines:
        raise LookupError("no headlines on the page")
    return headlines


def search_stock(page, stock):
    """Search for one ticker and return the headlines on its quote page."""
    print(f"🔍 Searching for {stock}...")
    box = page.locator(search_box).first
    # Match the header by its text: Yahoo's generated CSS classes change between releases.
    # Including the ticker also stops us from reading the previous stock's page.
    header = page.locator("h1", has_text=f"({stock})").first

    # Yahoo clears the box if we type before its scripts have loaded, so retry the search.
    # Its search also mangles symbols such as ^GSPC, so finish by opening the quote page directly.
    for attempt in range(3):
        if attempt < 2:
            box.fill(stock)
            box.press("Enter")
        else:
            page.goto(f"{base_url}quote/{quote(stock)}/", wait_until="domcontentloaded")
        try:
            header.wait_for(timeout=6000)
            break
        except PlaywrightTimeout:
            if attempt == 2:
                raise LookupError("no quote page found") from None

    headlines = read_headlines(page)
    print(f"✅ {header.inner_text()}: {len(headlines)} headlines")
    return headlines


def scrape(page, stocks):
    """Return ({sheet_name: dataframe}, [tickers that failed])."""
    page.goto(base_url, wait_until="domcontentloaded")
    dismiss_cookies(page)
    main_headlines = read_headlines(page)
    print(f"✅ Front page: {len(main_headlines)} headlines")
    dfs = {"YahooFinance": pd.DataFrame(main_headlines, columns=columns)}

    failed = []
    for stock in stocks:
        try:
            dfs[stock] = pd.DataFrame(search_stock(page, stock), columns=columns)
        except Exception as e:
            print(f"❌ {stock}: {str(e).splitlines()[0]}")
            failed.append(stock)
    return dfs, failed


def yahoo_news(stocks=stock_list, filename='yahoo_headlines.xlsx', headed=False, slow_mo=0):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=not headed, slow_mo=slow_mo)
        try:
            # Yahoo turns away the default "HeadlessChrome" user agent
            agent = f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{browser.version} Safari/537.36"
            page = browser.new_page(user_agent=agent)
            dfs, failed = scrape(page, stocks)
        finally:
            browser.close()
    save_to_excel(dfs, filename)
    return failed


def main():
    # Windows consoles default to cp1252, which cannot print the emoji below
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tickers', nargs='*', default=stock_list, help=f"default: {' '.join(stock_list)}")
    parser.add_argument('-o', '--output', default='yahoo_headlines.xlsx', help="default: %(default)s")
    parser.add_argument('--headed', action='store_true', help="show the browser window")
    parser.add_argument('--slow-mo', type=int, default=0, metavar='MS', help="pause between browser actions")
    args = parser.parse_args()

    print(time.strftime("%Y-%m-%d %H:%M:%S"))
    stocks = list(dict.fromkeys(t.upper() for t in args.tickers))
    failed = yahoo_news(stocks, args.output, args.headed, args.slow_mo)
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}")


def print_tags(tags):
     print("-----------------------------")
     for i, tag in enumerate(tags, 1):
            text = tag.get_text(strip=True)
            if text:
                print(f"{i}. {text}")
     print("-----------------------------")


if __name__ == '__main__':
    main()
