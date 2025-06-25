from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd
import sys
import time
#pip freeze > requirements.txt
print(sys.version)
print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
print()
def yahoo_news():
    pw = sync_playwright().start()
    browser = pw.chromium.launch(
        headless=False,
        slow_mo=2000
    )
    page = browser.new_page()
    url = "https://ca.finance.yahoo.com/"
    
    subdomains=['','sports.','movies.','style.','finance.'] 
    page.goto(url)
    try:
        # Wait for the accept button to appear
        page.wait_for_selector("button:has-text('Accept all')", timeout=5000)
        page.click("button:has-text('Accept all')")
        print("Cookie banner accepted.")
    except TimeoutError:
        print("No cookie banner found or timed out.")

    soup = BeautifulSoup(page.content(),'html.parser')
    headlines=[]
    for tag in soup.find_all(["h2","h3"]):
         text = tag.get_text(strip=True)
         parent_link = tag.find_parent('a') or tag.find('a')
         href = parent_link['href'] if parent_link and parent_link.has_attr('href') else ""
         if text and href:
            if href.startswith("http"):
                full_link = href
            elif href.startswith("/") and not href.startswith("/#"):
                full_link = f"{url}{href}"
            else:
                # Skip anchor or invalid link
                continue

            # Skip links that are just the base URL
            skip = False
            for ext in subdomains:
                base_url = f"https://ca.{ext}yahoo.com".rstrip("/")
                if full_link.rstrip("/") == base_url:
                    skip = True
                    continue  # Skip this link if it matches any base URL
            if skip:
                continue
            headlines.append({
                "NEWS": text,
                "LINK": f'=HYPERLINK("{full_link}", "{full_link}")',
                "Keyword" : "tbd"
            })

    df = pd.DataFrame(headlines)
    with pd.ExcelWriter('yahoo_headlines.xlsx', engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Headlines')
        workbook  = writer.book
        worksheet = writer.sheets['Headlines']

        # Convert the DataFrame to an Excel Table and set style
        (max_row, max_col) = df.shape
        worksheet.add_table(0, 0, max_row, max_col - 1, {
            'columns': [{'header': col} for col in df.columns],
            'name': 'NewsTable',
            'style': 'Table Style Medium 2'  # This is "Dark Teal, Medium 2"
        })

    #df.to_csv("yahoo_headlines.csv",index=False)
    print("Saved to yahoo_headlines.csv")
    #h2_tags = soup.find_all("h2")
    #h3_tags = soup.find_all("h3")
    #print_tags(h2_tags)
    #print_tags(h3_tags)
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

#headers and links
def dataframe(tags):
     df = pd.DataFrame()
     
if __name__ == '__main__':
    yahoo_news()