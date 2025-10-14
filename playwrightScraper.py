from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd
import sys
import time
import re
#pip freeze > requirements.txt

print(sys.version)
print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
print()
# === Global Config ===
# === Globals ===
base_url = "https://ca.finance.yahoo.com/"
subdomains = ['', 'sports.', 'movies.', 'style.', 'finance.']
stock_list = ['PLTR', 'NVDA', 'SOUN', 'BTC-USD']

def accept_cookies(page):
    try:
        page.wait_for_selector("button:has-text('Accept all')", timeout=5000)
        page.click("button:has-text('Accept all')")
        print("Cookie banner accepted.")
    except Exception:
        print("No cookie banner found or timed out.")

def extract_headlines(soup):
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

def save_to_excel(dfs_dict, filename='yahoo_headlines.xlsx'):
    """
    dfs_dict: dict of {sheet_name: dataframe}
    """
    with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
        for sheet_name, df in dfs_dict.items():
            df.to_excel(writer, index=False, sheet_name=sheet_name)
            workbook = writer.book
            worksheet = writer.sheets[sheet_name]
            max_row, max_col = df.shape
            worksheet.add_table(0, 0, max_row, max_col - 1, {
                'columns': [{'header': col} for col in df.columns],
                'name': sanitize_excel_name(f"{sheet_name}_table"),
                'style': 'Table Style Medium 2'
            })
              # === Adjust column widths ===
            # for idx, col in enumerate(df.columns):
            #     # Get max length of column
            #     column_len = df[col].astype(str).map(len).max()
            #     # Set width (with some padding)
            #     column_width = max(column_len, len(col)) + 5
            #     worksheet.set_column(idx, idx, column_width)
            if "NEWS" in df.columns:
                news_col_index = df.columns.get_loc("NEWS")
                max_len = df["NEWS"].astype(str).map(len).max()
                width = max(max_len, len("NEWS")) + 5
                worksheet.set_column(news_col_index, news_col_index, width)
    print(f"Saved to {filename}")

def search_stocks(page, stock_list,dfs):
    for stock in stock_list:
        try:
            print(f"🔍 Searching for {stock}...")
            # Fill in the search bar and submit
            page.wait_for_selector("input[id*='sbq'], input[placeholder*='Search']", timeout=10000)
            page.locator("input[id*='sbq'], input[placeholder*='Search']").fill(stock)
            page.keyboard.press("Enter")

            # page.get_by_placeholder("Search for news, symbols or companies").fill(stock)
            # page.locator("#ybar-search").click()

            # Wait specifically for the stock's h1 header with the correct class
            header_locator = page.locator("h1.yf-4vbjci")
            header_locator.wait_for(timeout=10000)  # wait up to 10 seconds

            # Confirm it includes the stock ticker
            header_text = header_locator.inner_text()
            if f"({stock.upper()})" in header_text:
                print(f"✅ Found: {header_text}")
                #page.screenshot(path=f"{stock}_search_result.png")
            else:
                print(f"⚠️ Unexpected header for {stock}: {header_text}")
            try :
                stock_headlines = extract_headlines(BeautifulSoup(page.content(),'html.parser'))
                print(f"✅ headlines extracted: {header_text}")
                dfs[stock] = pd.DataFrame(stock_headlines)
            except Exception as e:
                print(f"❌ Error with extracting headlines {stock}: {e}")
                
            
           
           
        except Exception as e:
            print(f"❌ Error with {stock}: {e}")
    
    return dfs
def sanitize_excel_name(name):
    # Replace invalid Excel characters with underscore
    return re.sub(r'[\\/*?:\[\]-]', '_', name)




def yahoo_news():
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=False, slow_mo=1000)
    page = browser.new_page()
 

    page.goto(base_url)
    accept_cookies(page)
    #main yahoo page
    soup = BeautifulSoup(page.content(), 'html.parser')
    main_headlines = extract_headlines(soup)
    dfs = {"YahooFinance": pd.DataFrame(main_headlines)}
    
    #search my stocks
    #stock_list = ['PLTR', 'NVDA', 'SOUN', 'BTC-USD']
    dfs = search_stocks(page,stock_list,dfs)

    save_to_excel(dfs)
    #close
    page.close()
    browser.close()
    pw.stop()



def print_tags(tags):
     print("-----------------------------")
     for i, tag in enumerate(tags, 1):
            text = tag.get_text(strip=True)
            if text:
                print(f"{i}. {text}")
     print("-----------------------------")

if __name__ == '__main__':
    yahoo_news()
